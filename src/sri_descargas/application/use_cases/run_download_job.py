"""Caso de uso ejecutar trabajo: lo inicia, lo entrega al ejecutor y registra cómo termina.

Un fallo informado por el ejecutor deja el trabajo en ``FAILED`` con su código; cualquier otro
error deja ``INTERNAL_ERROR`` con un mensaje fijo, sin el detalle del error, que podría contener
la clave del SRI. Al llegar a un estado final el trabajo descarta la clave.
"""

import logging
from dataclasses import replace

from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_runner import CancelSignal, JobRunner, ProgressReporter
from sri_descargas.application.ports.key_state_repository import KeyStateRepository
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import JobError, JobSummary, Progress

_LOGGER = logging.getLogger(__name__)
_INTERNAL_ERROR_MESSAGE = "Ocurrió un error interno al ejecutar la descarga."


class JobProgressReporter:
    """Recibe lo que informa el ejecutor y lo aplica al trabajo."""

    def __init__(self, job: DownloadJob, clock: Clock) -> None:
        """Asocia el reportero a un trabajo y al reloj que marca el inicio de la descarga."""
        self._job = job
        self._clock = clock

    def report(self, progress: Progress) -> None:
        """Reemplaza el progreso y marca el inicio de la descarga de XML la primera vez."""
        if progress.step is ProgressStep.DOWNLOADING_XML:
            self._job.mark_downloading_started(self._clock.now())
        self._job.update_progress(progress)

    def awaiting_captcha(self) -> None:
        """Pasa el trabajo a ``AWAITING_CAPTCHA``."""
        self._job.request_captcha()

    def captcha_resolved(self) -> None:
        """Devuelve el trabajo a ``RUNNING``."""
        self._job.resume_after_captcha()


class RunDownloadJob:
    """Ejecuta un trabajo con el ``JobRunner`` y lo deja en su estado final."""

    def __init__(
        self, runner: JobRunner, clock: Clock, key_states: KeyStateRepository | None = None
    ) -> None:
        """Recibe el ejecutor, el reloj y, si se desea, dónde guardar las claves sin descargar."""
        self._runner = runner
        self._clock = clock
        self._key_states = key_states

    def execute(self, job: DownloadJob, cancel: CancelSignal) -> None:
        """Inicia el trabajo, lo ejecuta y lo deja ``COMPLETED``, ``FAILED`` o ``CANCELLED``."""
        job.start(self._clock.now())
        reporter: ProgressReporter = JobProgressReporter(job, self._clock)
        try:
            summary = self._runner.run(job, reporter, cancel)
        except JobFailedError as failure:
            self._fail(job, JobError(failure.code, failure.message))
        except Exception as error:  # el trabajo debe terminar siempre en un estado final
            _LOGGER.error("Error inesperado en el trabajo %s: %s", job.job_id, type(error).__name__)
            self._fail(job, JobError(ErrorCode.INTERNAL_ERROR, _INTERNAL_ERROR_MESSAGE))
        else:
            if cancel.is_set():
                self._cancel(job, summary)
            else:
                self._complete(job, summary)
            self._record_keys(job)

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

    def _fail(self, job: DownloadJob, error: JobError) -> None:
        """Termina el trabajo con un error de ejecución."""
        self._finish_progress(job, "La descarga terminó con un error.")
        job.fail(error, None, self._clock.now())
