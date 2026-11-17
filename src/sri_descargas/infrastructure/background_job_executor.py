"""Ejecutor en segundo plano: corre cada trabajo en su propio hilo para no bloquear la petición."""

import logging
import threading
from dataclasses import dataclass

from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.download_job import DownloadJob

_LOGGER = logging.getLogger(__name__)
_DEFAULT_STOP_TIMEOUT = 30.0


@dataclass(frozen=True)
class _RunningJob:
    """Hilo de un trabajo y la señal con la que se le pide detenerse."""

    thread: threading.Thread
    cancel: threading.Event


class BackgroundJobExecutor:
    """Implementa ``JobScheduler`` lanzando ``RunDownloadJob`` en un hilo por trabajo."""

    def __init__(
        self, run_job: RunDownloadJob, stop_timeout: float = _DEFAULT_STOP_TIMEOUT
    ) -> None:
        """Recibe el caso de uso que ejecuta un trabajo y cuánto espera a que se detenga."""
        self._run_job = run_job
        self._stop_timeout = stop_timeout
        self._running: dict[str, _RunningJob] = {}
        self._lock = threading.Lock()

    def schedule(self, job: DownloadJob) -> None:
        """Lanza el trabajo en un hilo y vuelve de inmediato."""
        cancel = threading.Event()
        thread = threading.Thread(
            target=self._run_job.execute,
            args=(job, cancel),
            name=f"download-job-{job.job_id}",
            daemon=True,
        )
        with self._lock:
            self._running[job.job_id] = _RunningJob(thread, cancel)
        thread.start()

    def cancel(self, job_id: str) -> None:
        """Pide detener el trabajo y espera a que su hilo termine, hasta ``stop_timeout``."""
        with self._lock:
            running = self._running.get(job_id)
        if running is None:
            return
        running.cancel.set()
        running.thread.join(self._stop_timeout)

    def shutdown(self) -> None:
        """Interrumpe todos los trabajos activos y espera a que se detengan."""
        with self._lock:
            running = dict(self._running)
        for job_id, item in running.items():
            if item.thread.is_alive():
                _LOGGER.info("Trabajo %s INTERRUMPIDO por la parada del servidor.", job_id)
                item.cancel.set()
        for item in running.values():
            item.thread.join(self._stop_timeout)

    def wait(self, timeout: float | None = None) -> None:
        """Espera a que terminen los trabajos lanzados, hasta ``timeout`` segundos por trabajo."""
        with self._lock:
            threads = [item.thread for item in self._running.values()]
        for thread in threads:
            thread.join(timeout)
