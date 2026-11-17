"""Caso de uso cancelar trabajo: detiene un trabajo activo conservando lo ya procesado."""

from sri_descargas.application.job_errors import JobAlreadyFinishedError, JobNotFoundError
from sri_descargas.application.job_snapshot import JobSnapshot
from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_repository import JobRepository
from sri_descargas.application.ports.job_scheduler import JobScheduler
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.progress_estimator import compute_progress


class CancelDownloadJob:
    """Cancela un trabajo pidiéndolo al programador, sin conocer cómo se ejecuta."""

    def __init__(self, repository: JobRepository, scheduler: JobScheduler, clock: Clock) -> None:
        """Recibe el registro de trabajos, el programador y el reloj."""
        self._repository = repository
        self._scheduler = scheduler
        self._clock = clock

    def execute(self, job_id: str) -> JobSnapshot:
        """Cancela el trabajo y responde cuando ya se detuvo.

        Args:
            job_id: Identificador del trabajo a cancelar.

        Returns:
            El trabajo en ``CANCELLED`` con su progreso.

        Raises:
            JobNotFoundError: Si no existe un trabajo con ese identificador.
            JobAlreadyFinishedError: Si el trabajo ya estaba en un estado final.
        """
        job = self._repository.get(job_id)
        if job is None:
            raise JobNotFoundError
        if job.status.is_final:
            raise JobAlreadyFinishedError
        self._scheduler.cancel(job_id)
        if not job.status.is_final:  # el ejecutor no lo atendía (p. ej. nunca arrancó)
            job.cancel(None, self._clock.now())
        if job.status is not JobStatus.CANCELLED:  # terminó por su cuenta mientras se cancelaba
            raise JobAlreadyFinishedError
        return JobSnapshot(job, compute_progress(job, self._clock.now()))
