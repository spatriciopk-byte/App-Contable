"""Puerto JobScheduler: entrega un trabajo recién creado para que se ejecute sin bloquear."""

from typing import Protocol

from sri_descargas.domain.download_job import DownloadJob


class JobScheduler(Protocol):
    """Programa la ejecución de un trabajo; la petición que lo creó no espera a que termine."""

    def schedule(self, job: DownloadJob) -> None:
        """Pone el trabajo en ejecución en segundo plano."""
        ...
