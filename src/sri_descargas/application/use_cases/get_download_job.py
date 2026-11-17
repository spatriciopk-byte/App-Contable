"""Caso de uso consultar trabajo de descarga: estado, progreso, tiempos y rango efectivo."""

from sri_descargas.application.job_errors import JobNotFoundError
from sri_descargas.application.job_snapshot import JobSnapshot
from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_repository import JobRepository
from sri_descargas.domain.progress_estimator import compute_progress


class GetDownloadJob:
    """Consulta un trabajo por su identificador con el progreso calculado al momento."""

    def __init__(self, repository: JobRepository, clock: Clock) -> None:
        """Recibe el registro de trabajos y el reloj."""
        self._repository = repository
        self._clock = clock

    def execute(self, job_id: str) -> JobSnapshot:
        """Devuelve el trabajo y su progreso.

        Args:
            job_id: Identificador del trabajo.

        Returns:
            El trabajo con su progreso (porcentaje, tiempo transcurrido y estimado).

        Raises:
            JobNotFoundError: Si no existe un trabajo con ese identificador.
        """
        job = self._repository.get(job_id)
        if job is None:
            raise JobNotFoundError
        return JobSnapshot(job, compute_progress(job, self._clock.now()))
