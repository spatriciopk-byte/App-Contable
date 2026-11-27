"""Trabajo de descarga: entidad en memoria con las transiciones de estado válidas (DG-001, MD-002).

El trabajo guarda la clave del SRI solo mientras está activo: al llegar a un estado final se
descarta. Las transiciones se declaran en una tabla, no en cadenas de ``if``, para que un estado
nuevo se agregue sin tocar los métodos.
"""

from dataclasses import dataclass, field
from datetime import date, datetime

from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.job_outcome_enum import JobOutcome
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.job_errors import InvalidJobTransitionError
from sri_descargas.domain.job_models import JobError, JobSummary, NotDownloadedKey, Progress

_TRANSITIONS: dict[JobStatus, frozenset[JobStatus]] = {
    JobStatus.QUEUED: frozenset({JobStatus.RUNNING, JobStatus.CANCELLED}),
    JobStatus.RUNNING: frozenset(
        {JobStatus.AWAITING_CAPTCHA, JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED}
    ),
    JobStatus.AWAITING_CAPTCHA: frozenset(
        {JobStatus.RUNNING, JobStatus.FAILED, JobStatus.CANCELLED}
    ),
    JobStatus.COMPLETED: frozenset(),
    JobStatus.FAILED: frozenset(),
    JobStatus.CANCELLED: frozenset(),
}
# Códigos con los que un trabajo puede fallar (MD-002); los demás son errores de la petición
_EXECUTION_ERRORS = frozenset(
    {
        ErrorCode.SRI_CREDENTIALS_REJECTED,
        ErrorCode.SRI_UNAVAILABLE,
        ErrorCode.CAPTCHA_TIMEOUT,
        ErrorCode.STORAGE_ERROR,
        ErrorCode.INTERNAL_ERROR,
    }
)
# Errores que solo pueden ocurrir al usar el portal; los trabajos sin portal no los tienen
_PORTAL_ERRORS = frozenset({ErrorCode.SRI_CREDENTIALS_REJECTED, ErrorCode.CAPTCHA_TIMEOUT})
# Tipos de trabajo que traen sus claves y por eso nunca abren el portal ni piden captcha
_NO_PORTAL_KINDS = frozenset({JobKind.RETRY, JobKind.LISTING})


@dataclass(eq=False)
class DownloadJob:
    """Trabajo de descarga de un cliente y un rango de fechas.

    Attributes:
        job_id: Identificador UUID v4 del trabajo.
        kind: ``DOWNLOAD``, ``RETRY`` o ``LISTING`` (listado subido).
        identification: Cédula o RUC del cliente; interna, nunca se devuelve completa.
        password: Clave del SRI; solo en memoria y ``None`` desde que el trabajo termina.
        date_from: Primer día solicitado.
        date_to: Último día solicitado, antes del recorte a hoy.
        effective_date_from: Primer día que procesa el trabajo.
        effective_date_to: Último día que procesa el trabajo (``date_to`` recortado a hoy).
        voucher_types: Códigos de tipo de comprobante solicitados.
        download_mode: Modo de descarga ya resuelto.
        created_at: Momento en que se aceptó el trabajo.
        retry_of: Trabajo cuyas claves reintenta, solo si ``kind`` es ``RETRY``.
        status: Estado actual.
        outcome: Resultado, solo en ``COMPLETED``.
        started_at: Momento en que pasó a ``RUNNING``.
        finished_at: Momento en que llegó a un estado final.
        progress: Paso en curso y avance.
        summary: Resumen de lo procesado, presente en los estados finales.
        error: Error de ejecución, solo en ``FAILED``.
        downloading_started_at: Momento en que entró en ``DOWNLOADING_XML``; base de la estimación.
        keys_to_query: Claves de acceso válidas que trae un ``RETRY`` o un ``LISTING``; vacío en
            una descarga normal, que las obtiene del portal.
        invalid_keys: Claves inválidas del listado de un ``LISTING``; vacío en los demás.
    """

    job_id: str
    kind: JobKind
    identification: str = field(repr=False)
    password: str | None = field(repr=False)
    date_from: date
    date_to: date
    effective_date_from: date
    effective_date_to: date
    voucher_types: tuple[str, ...]
    download_mode: DownloadMode
    created_at: datetime
    retry_of: str | None = None
    status: JobStatus = JobStatus.QUEUED
    outcome: JobOutcome | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    progress: Progress = field(default_factory=Progress.initial)
    summary: JobSummary | None = None
    error: JobError | None = None
    downloading_started_at: datetime | None = None
    keys_to_query: tuple[str, ...] = ()
    invalid_keys: tuple[NotDownloadedKey, ...] = ()

    @property
    def uses_portal(self) -> bool:
        """Indica si el trabajo abre el portal; ``RETRY`` y ``LISTING`` traen sus claves."""
        return self.kind not in _NO_PORTAL_KINDS

    def start(self, now: datetime) -> None:
        """Pasa de ``QUEUED`` a ``RUNNING`` y fija la hora de inicio."""
        self._check_transition(JobStatus.RUNNING)
        self.started_at = now
        self.status = JobStatus.RUNNING

    def request_captcha(self) -> None:
        """Pasa de ``RUNNING`` a ``AWAITING_CAPTCHA``; un trabajo sin portal no pide captcha."""
        if not self.uses_portal:
            raise InvalidJobTransitionError("Este trabajo no usa el portal y no pide captcha.")
        self._check_transition(JobStatus.AWAITING_CAPTCHA)
        self.status = JobStatus.AWAITING_CAPTCHA

    def resume_after_captcha(self) -> None:
        """Vuelve de ``AWAITING_CAPTCHA`` a ``RUNNING`` cuando el contador resuelve el captcha."""
        if self.status is not JobStatus.AWAITING_CAPTCHA:
            raise InvalidJobTransitionError("El trabajo no está esperando un captcha.")
        self._check_transition(JobStatus.RUNNING)
        self.status = JobStatus.RUNNING

    def complete(self, summary: JobSummary, now: datetime) -> None:
        """Pasa de ``RUNNING`` a ``COMPLETED`` con el resultado según los faltantes del resumen."""
        self._check_transition(JobStatus.COMPLETED)
        self.outcome = (
            JobOutcome.COMPLETED_WITH_MISSING
            if summary.totals.missing > 0
            else JobOutcome.COMPLETED
        )
        self._finish(JobStatus.COMPLETED, summary, now)

    def fail(self, error: JobError, summary: JobSummary | None, now: datetime) -> None:
        """Pasa a ``FAILED`` con un error de ejecución y lo procesado hasta ese momento."""
        self._check_failure(error.code)
        self._check_transition(JobStatus.FAILED)
        self.error = error
        self._finish(JobStatus.FAILED, summary, now)

    def cancel(self, summary: JobSummary | None, now: datetime) -> None:
        """Pasa a ``CANCELLED`` desde cualquier estado activo."""
        self._check_transition(JobStatus.CANCELLED)
        self._finish(JobStatus.CANCELLED, summary, now)

    def mark_downloading_started(self, now: datetime) -> None:
        """Marca el inicio de la descarga de XML una sola vez; es la base de la estimación."""
        if self.downloading_started_at is None:
            self.downloading_started_at = now

    def update_progress(self, progress: Progress) -> None:
        """Reemplaza el progreso mientras el trabajo sigue activo."""
        if self.status.is_final:
            raise InvalidJobTransitionError("Un trabajo terminado no admite cambios de progreso.")
        self.progress = progress

    def _check_transition(self, target: JobStatus) -> None:
        """Lanza el error del dominio si la tabla no permite pasar al estado indicado."""
        if target not in _TRANSITIONS[self.status]:
            raise InvalidJobTransitionError(
                f"No se puede pasar de {self.status.value} a {target.value}."
            )

    def _check_failure(self, code: ErrorCode) -> None:
        """Valida que el código sea de ejecución y compatible con el tipo y el estado."""
        if code not in _EXECUTION_ERRORS:
            raise InvalidJobTransitionError(f"{code.value} no es un error de ejecución.")
        if not self.uses_portal and code in _PORTAL_ERRORS:
            raise InvalidJobTransitionError(
                f"Un trabajo {self.kind.value} no puede fallar con {code.value}."
            )
        waiting = self.status is JobStatus.AWAITING_CAPTCHA
        if self.status.is_active and (code is ErrorCode.CAPTCHA_TIMEOUT) != waiting:
            raise InvalidJobTransitionError(
                f"{code.value} no corresponde al estado {self.status.value}."
            )

    def _finish(self, final: JobStatus, summary: JobSummary | None, now: datetime) -> None:
        """Cierra el trabajo: fija hora, resumen y descarta la clave; el estado final va al último.

        El estado final se asigna al último para que una consulta desde otro hilo nunca vea un
        trabajo terminado sin su resumen, su resultado ni su error.
        """
        self.finished_at = now
        self.summary = summary if summary is not None else JobSummary.empty()
        self.password = None
        self.status = final
