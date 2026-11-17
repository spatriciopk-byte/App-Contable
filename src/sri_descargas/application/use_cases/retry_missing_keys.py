"""Caso de uso reintentar claves faltantes: crea un trabajo RETRY que consulta solo las FALTANTE.

El reintento solo usa el web service público del SRI: no recibe ni guarda la clave del SRI y no
abre el portal. No reabre el trabajo original: crea uno nuevo con su propio identificador.
"""

from collections.abc import Callable
from uuid import uuid4

from sri_descargas.application.job_errors import (
    JobInProgressError,
    JobNotFoundError,
    JobNotRetryableError,
)
from sri_descargas.application.job_snapshot import JobSnapshot
from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_repository import JobRepository
from sri_descargas.application.ports.job_scheduler import JobScheduler
from sri_descargas.application.ports.key_state_repository import KeyStateRepository
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.progress_estimator import compute_progress


def _new_job_id() -> str:
    """Genera un identificador UUID v4 para el trabajo."""
    return str(uuid4())


class RetryMissingKeys:
    """Crea el trabajo de reintento de las claves ``FALTANTE`` de un trabajo terminado."""

    def __init__(
        self,
        repository: JobRepository,
        key_states: KeyStateRepository,
        scheduler: JobScheduler,
        clock: Clock,
        new_job_id: Callable[[], str] = _new_job_id,
    ) -> None:
        """Recibe los registros de trabajos y de claves, el programador, el reloj y los ids."""
        self._repository = repository
        self._key_states = key_states
        self._scheduler = scheduler
        self._clock = clock
        self._new_job_id = new_job_id

    def execute(self, job_id: str) -> DownloadJob:
        """Crea el trabajo de reintento.

        Args:
            job_id: Identificador del trabajo terminado cuyas claves ``FALTANTE`` se reintentan.

        Returns:
            El trabajo nuevo, en estado ``QUEUED`` y de tipo ``RETRY``.

        Raises:
            JobNotFoundError: Si no existe un trabajo con ese identificador.
            JobInProgressError: Si el trabajo aún no terminó o hay otro trabajo activo.
            JobNotRetryableError: Si el trabajo no tiene claves ``FALTANTE``.
        """
        source = self._repository.get(job_id)
        if source is None:
            raise JobNotFoundError
        now = self._clock.now()
        if source.status.is_active:
            raise JobInProgressError(JobSnapshot(source, compute_progress(source, now)))
        missing = self._key_states.missing_keys(job_id)
        if not missing:
            raise JobNotRetryableError
        job = DownloadJob(
            job_id=self._new_job_id(),
            kind=JobKind.RETRY,
            identification=source.identification,
            password=None,
            date_from=source.date_from,
            date_to=source.date_to,
            effective_date_from=source.effective_date_from,
            effective_date_to=source.effective_date_to,
            voucher_types=source.voucher_types,
            download_mode=DownloadMode.FAILED_ONLY,
            created_at=now,
            retry_of=source.job_id,
            keys_to_query=tuple(key.access_key for key in missing),
        )
        active = self._repository.register_if_idle(job)
        if active is not None:
            raise JobInProgressError(JobSnapshot(active, compute_progress(active, now)))
        self._scheduler.schedule(job)
        return job
