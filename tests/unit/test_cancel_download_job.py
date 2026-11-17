"""Pruebas unitarias de cancelar un trabajo: CANCELLED, ya terminado, desconocido y señal."""

import pytest

from sri_descargas.application.job_errors import JobAlreadyFinishedError, JobNotFoundError
from sri_descargas.application.use_cases.cancel_download_job import CancelDownloadJob
from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.infrastructure.background_job_executor import BackgroundJobExecutor
from sri_descargas.infrastructure.memory.in_memory_job_repository import InMemoryJobRepository
from tests.unit.job_fakes import BlockingRunner, FixedClock, RecordingScheduler, summary
from tests.unit.test_download_job import make_job, to_status


def build_with_job(
    status: JobStatus = JobStatus.QUEUED,
) -> tuple[CancelDownloadJob, DownloadJob, RecordingScheduler]:
    repository, scheduler = InMemoryJobRepository(), RecordingScheduler()
    job = to_status(make_job(), status)
    repository.register_if_idle(job)
    return CancelDownloadJob(repository, scheduler, FixedClock()), job, scheduler


def test_un_trabajo_en_cola_sin_hilo_que_lo_detenga_queda_cancelled() -> None:
    cancel, job, scheduler = build_with_job(JobStatus.QUEUED)

    snapshot = cancel.execute(job.job_id)

    assert snapshot.job.status is JobStatus.CANCELLED
    assert job.password is None
    assert scheduler.cancelled == [job.job_id]


@pytest.mark.parametrize("status", [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED])
def test_un_trabajo_ya_terminado_se_rechaza_sin_tocar_al_ejecutor(status: JobStatus) -> None:
    cancel, job, scheduler = build_with_job(status)

    with pytest.raises(JobAlreadyFinishedError):
        cancel.execute(job.job_id)

    assert job.status is status
    assert scheduler.cancelled == []


def test_un_trabajo_desconocido_lanza_job_not_found() -> None:
    cancel, _, _ = build_with_job()

    with pytest.raises(JobNotFoundError):
        cancel.execute("no-existe")


def test_si_el_trabajo_termina_mientras_se_cancela_se_informa_como_ya_terminado() -> None:
    repository, clock = InMemoryJobRepository(), FixedClock()
    job = to_status(make_job(), JobStatus.RUNNING)
    repository.register_if_idle(job)

    class FinishingScheduler(RecordingScheduler):
        def cancel(self, job_id: str) -> None:
            super().cancel(job_id)
            job.complete(summary(), clock.now())

    with pytest.raises(JobAlreadyFinishedError):
        CancelDownloadJob(repository, FinishingScheduler(), clock).execute(job.job_id)

    assert job.status is JobStatus.COMPLETED


def test_cancelar_un_trabajo_en_curso_conserva_lo_procesado_y_descarta_la_clave() -> None:
    runner = BlockingRunner(summary(missing=7))
    clock, repository = FixedClock(), InMemoryJobRepository()
    executor = BackgroundJobExecutor(RunDownloadJob(runner, clock))
    job = make_job()
    repository.register_if_idle(job)
    executor.schedule(job)
    assert runner.started.wait(timeout=5)

    snapshot = CancelDownloadJob(repository, executor, clock).execute(job.job_id)

    assert snapshot.job.status is JobStatus.CANCELLED
    assert runner.saw_cancel
    assert job.summary is not None
    assert job.summary.totals.downloaded == 3  # lo ya procesado se conserva
    assert job.summary.totals.missing == 7
    assert job.password is None
