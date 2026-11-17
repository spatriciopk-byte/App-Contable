"""Pruebas unitarias del ejecutor en segundo plano: el trabajo corre en otro hilo sin bloquear."""

import threading

from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.infrastructure.background_job_executor import BackgroundJobExecutor
from tests.unit.job_fakes import FixedClock, ScriptedRunner
from tests.unit.test_download_job import make_job


def test_el_trabajo_corre_en_otro_hilo_y_schedule_no_espera_a_que_termine() -> None:
    started, release = threading.Event(), threading.Event()
    seen_threads: list[int] = []

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        seen_threads.append(threading.get_ident())
        started.set()
        assert release.wait(timeout=5)

    executor = BackgroundJobExecutor(RunDownloadJob(ScriptedRunner(script), FixedClock()))
    job = make_job()

    executor.schedule(job)

    assert started.wait(timeout=5)
    assert job.status is JobStatus.RUNNING
    assert seen_threads[0] != threading.get_ident()
    release.set()
    executor.wait(timeout=5)
    assert job.status is JobStatus.COMPLETED


def test_un_error_inesperado_en_el_hilo_deja_el_trabajo_failed_sin_propagarse() -> None:
    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        raise RuntimeError("falla")

    executor = BackgroundJobExecutor(RunDownloadJob(ScriptedRunner(script), FixedClock()))
    job = make_job()

    executor.schedule(job)
    executor.wait(timeout=5)

    assert job.status is JobStatus.FAILED


def test_wait_no_falla_si_no_hay_trabajos_programados() -> None:
    BackgroundJobExecutor(RunDownloadJob(ScriptedRunner(), FixedClock())).wait(timeout=1)
