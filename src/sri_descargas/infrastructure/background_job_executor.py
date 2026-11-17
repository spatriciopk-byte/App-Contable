"""Ejecutor en segundo plano: corre cada trabajo en su propio hilo para no bloquear la petición."""

import threading

from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.download_job import DownloadJob


class BackgroundJobExecutor:
    """Implementa ``JobScheduler`` lanzando ``RunDownloadJob`` en un hilo por trabajo."""

    def __init__(self, run_job: RunDownloadJob) -> None:
        """Recibe el caso de uso que ejecuta un trabajo."""
        self._run_job = run_job
        self._threads: list[threading.Thread] = []
        self._lock = threading.Lock()

    def schedule(self, job: DownloadJob) -> None:
        """Lanza el trabajo en un hilo y vuelve de inmediato."""
        thread = threading.Thread(
            target=self._run_job.execute,
            args=(job, threading.Event()),
            name=f"download-job-{job.job_id}",
            daemon=True,
        )
        with self._lock:
            self._threads.append(thread)
        thread.start()

    def wait(self, timeout: float | None = None) -> None:
        """Espera a que terminen los trabajos lanzados, hasta ``timeout`` segundos por trabajo."""
        with self._lock:
            threads = list(self._threads)
        for thread in threads:
            thread.join(timeout)
