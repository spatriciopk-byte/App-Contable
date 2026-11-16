"""Registro en memoria de los trabajos de descarga, seguro entre hilos."""

from threading import Lock

from sri_descargas.domain.download_job import DownloadJob


class InMemoryJobRepository:
    """Guarda los trabajos del servidor; un solo trabajo puede estar activo a la vez."""

    def __init__(self) -> None:
        """Crea un registro vacío."""
        self._jobs: dict[str, DownloadJob] = {}
        self._lock = Lock()

    def register_if_idle(self, job: DownloadJob) -> DownloadJob | None:
        """Registra el trabajo si no hay otro activo; si lo hay, lo devuelve sin registrar."""
        with self._lock:
            current = self._active_unlocked()
            if current is not None:
                return current
            self._jobs[job.job_id] = job
            return None

    def get(self, job_id: str) -> DownloadJob | None:
        """Devuelve el trabajo con ese identificador, o ``None`` si no existe."""
        with self._lock:
            return self._jobs.get(job_id)

    def active(self) -> DownloadJob | None:
        """Devuelve el trabajo que ocupa el turno, o ``None`` si no hay ninguno activo."""
        with self._lock:
            return self._active_unlocked()

    def _active_unlocked(self) -> DownloadJob | None:
        """Busca el trabajo activo; quien llama ya tiene el cerrojo."""
        return next((job for job in self._jobs.values() if job.status.is_active), None)
