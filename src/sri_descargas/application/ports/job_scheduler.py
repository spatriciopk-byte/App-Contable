"""Puerto JobScheduler: ejecuta un trabajo sin bloquear y atiende su cancelación y la parada."""

from typing import Protocol

from sri_descargas.domain.download_job import DownloadJob


class JobScheduler(Protocol):
    """Programa la ejecución de un trabajo; la petición que lo creó no espera a que termine."""

    def schedule(self, job: DownloadJob) -> None:
        """Pone el trabajo en ejecución en segundo plano."""
        ...

    def cancel(self, job_id: str) -> None:
        """Pide detener el trabajo y espera a que el ejecutor se detenga y libere sus recursos.

        Si el ejecutor no conoce el trabajo (por ejemplo, aún no empezó), no hace nada.
        """
        ...

    def shutdown(self) -> None:
        """Interrumpe los trabajos activos y espera a que se detengan al parar el servidor."""
        ...
