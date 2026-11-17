"""Caso de uso ejecutar trabajo: lo inicia, lo entrega al ejecutor y registra cómo termina.

Un fallo informado por el ejecutor deja el trabajo en ``FAILED`` con su código; cualquier otro
error deja ``INTERNAL_ERROR`` con un mensaje fijo, sin el detalle del error, que podría contener
la clave del SRI. Al llegar a un estado final el trabajo descarta la clave.

Cada ejecución se registra en la bitácora con un evento de inicio y uno de fin (``EXITOSO``,
``FALLIDO`` o ``INTERRUMPIDO``), que se escribe siempre. La clave del SRI nunca pasa por ella.
"""

import logging
from dataclasses import replace

from sri_descargas.application.ports.audit_log import AuditLog
from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_runner import CancelSignal, JobRunner, ProgressReporter
from sri_descargas.application.ports.key_state_repository import KeyStateRepository
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.enums.run_result_enum import RunResult
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import JobError, JobSummary, Progress

_LOGGER = logging.getLogger(__name__)
_INTERNAL_ERROR_MESSAGE = "Ocurrió un error interno al ejecutar la descarga."
_STEPS = list(ProgressStep)


def _step_label(job: DownloadJob) -> str | None:
    """Último paso alcanzado como ``pNN nombre``; ``None`` si el trabajo no salió de la espera."""
    step = job.progress.step
    if step is ProgressStep.WAITING:
        return None
    return f"p{_STEPS.index(step):02d} {step.value.lower().replace('_', '-')}"


class JobProgressReporter:
    """Recibe lo que informa el ejecutor y lo aplica al trabajo."""

    def __init__(
        self,
        job: DownloadJob,
        clock: Clock,
        audit_log: AuditLog | None = None,
        run_id: str | None = None,
    ) -> None:
        """Asocia el reportero a un trabajo, al reloj y, si la hay, a la bitácora."""
        self._job = job
        self._clock = clock
        self._audit_log = audit_log
        self._run_id = run_id

    def report(self, progress: Progress) -> None:
        """Reemplaza el progreso y marca el inicio de la descarga de XML la primera vez."""
        if progress.step is ProgressStep.DOWNLOADING_XML:
            self._job.mark_downloading_started(self._clock.now())
        self._job.update_progress(progress)

    def record_step(
        self, step_number: int, step_name: str, status: AuditStatus, detail: str
    ) -> None:
        """Registra un paso del ejecutor en la bitácora sin detener el trabajo si falla."""
        if self._audit_log is None or self._run_id is None:
            return
        try:
            self._audit_log.record(self._run_id, step_number, step_name, status, detail)
        except OSError as error:
            _LOGGER.error("No se pudo registrar un paso en la bitácora: %s", type(error).__name__)

    def awaiting_captcha(self) -> None:
        """Pasa el trabajo a ``AWAITING_CAPTCHA``."""
        self._job.request_captcha()

    def captcha_resolved(self) -> None:
        """Devuelve el trabajo a ``RUNNING``."""
        self._job.resume_after_captcha()


class RunDownloadJob:
    """Ejecuta un trabajo con el ``JobRunner`` y lo deja en su estado final."""

    def __init__(
        self,
        runner: JobRunner,
        clock: Clock,
        key_states: KeyStateRepository | None = None,
        audit_log: AuditLog | None = None,
    ) -> None:
        """Recibe el ejecutor, el reloj y, si se desea, las claves sin descargar y la bitácora."""
        self._runner = runner
        self._clock = clock
        self._key_states = key_states
        self._audit_log = audit_log

    def execute(self, job: DownloadJob, cancel: CancelSignal) -> None:
        """Inicia el trabajo, lo ejecuta y lo deja ``COMPLETED``, ``FAILED`` o ``CANCELLED``."""
        job.start(self._clock.now())
        run_id = self._start_audit(job)
        reporter: ProgressReporter = JobProgressReporter(job, self._clock, self._audit_log, run_id)
        result = RunResult.INTERRUPTED  # si algo aborta la ejecución, queda interrumpida
        last_step: str | None = None
        try:
            try:
                summary = self._runner.run(job, reporter, cancel)
            finally:
                last_step = _step_label(job)
        except JobFailedError as failure:
            result = RunResult.FAILED
            self._fail(job, JobError(failure.code, failure.message), failure.summary)
            self._record_keys(job)
        except Exception as error:  # el trabajo debe terminar siempre en un estado final
            result = RunResult.FAILED
            _LOGGER.error("Error inesperado en el trabajo %s: %s", job.job_id, type(error).__name__)
            self._fail(job, JobError(ErrorCode.INTERNAL_ERROR, _INTERNAL_ERROR_MESSAGE))
        else:
            if cancel.is_set():
                self._cancel(job, summary)
            else:
                result = RunResult.SUCCESS
                self._complete(job, summary)
            self._record_keys(job)
        finally:
            self._finish_audit(run_id, result, last_step)

    def _start_audit(self, job: DownloadJob) -> str | None:
        """Abre la ejecución en la bitácora; un fallo de escritura no detiene el trabajo."""
        if self._audit_log is None:
            return None
        try:
            return self._audit_log.start_run(job.identification)
        except OSError as error:
            _LOGGER.error("No se pudo abrir la bitácora: %s", type(error).__name__)
            return None

    def _finish_audit(self, run_id: str | None, result: RunResult, last_step: str | None) -> None:
        """Escribe el evento de fin de la ejecución, siempre que se haya podido abrir."""
        if self._audit_log is None or run_id is None:
            return
        try:
            self._audit_log.finish_run(run_id, result, last_step)
        except OSError as error:
            _LOGGER.error("No se pudo cerrar la bitácora: %s", type(error).__name__)

    def _record_keys(self, job: DownloadJob) -> None:
        """Guarda las claves sin descargar del trabajo para poder reintentarlas."""
        if self._key_states is not None and job.summary is not None:
            self._key_states.record(job.job_id, job.summary.not_downloaded)

    def _finish_progress(self, job: DownloadJob, message: str) -> None:
        """Deja el paso del trabajo en ``FINISHED`` antes de pasar a un estado final."""
        job.update_progress(replace(job.progress, step=ProgressStep.FINISHED, message=message))

    def _cancel(self, job: DownloadJob, summary: JobSummary) -> None:
        """Termina el trabajo como cancelado con lo procesado hasta detenerse."""
        if job.status.is_final:  # ya se canceló desde fuera si el ejecutor tardó en responder
            return
        self._finish_progress(job, "La descarga se canceló.")
        job.cancel(summary, self._clock.now())

    def _complete(self, job: DownloadJob, summary: JobSummary) -> None:
        """Termina el trabajo con el resumen del ejecutor."""
        self._finish_progress(job, "La descarga terminó.")
        job.complete(summary, self._clock.now())

    def _fail(self, job: DownloadJob, error: JobError, summary: JobSummary | None = None) -> None:
        """Termina el trabajo con un error de ejecución y lo procesado hasta entonces."""
        self._finish_progress(job, "La descarga terminó con un error.")
        job.fail(error, summary, self._clock.now())
