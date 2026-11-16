"""Puerto JobRepository: registro de trabajos de descarga con un solo trabajo activo a la vez."""

from typing import Protocol

from sri_descargas.domain.download_job import DownloadJob


class JobRepository(Protocol):
    """Guarda los trabajos del servidor y garantiza que solo uno ocupe el turno."""

    def register_if_idle(self, job: DownloadJob) -> DownloadJob | None:
        """Registra el trabajo si no hay otro activo.

        Args:
            job: Trabajo nuevo en estado ``QUEUED``.

        Returns:
            ``None`` si el trabajo quedó registrado; el trabajo activo, sin registrar el nuevo,
            si el turno estaba ocupado.
        """
        ...

    def get(self, job_id: str) -> DownloadJob | None:
        """Devuelve el trabajo con ese identificador, o ``None`` si no existe."""
        ...

    def active(self) -> DownloadJob | None:
        """Devuelve el trabajo que ocupa el turno, o ``None`` si no hay ninguno activo."""
        ...
