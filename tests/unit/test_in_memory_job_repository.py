"""Pruebas unitarias del registro en memoria: un solo trabajo activo y reloj del sistema."""

from datetime import date, datetime
from threading import Barrier, Thread

import pytest

from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.job_models import JobSummary, KeyTotals
from sri_descargas.infrastructure.memory.in_memory_job_repository import InMemoryJobRepository
from sri_descargas.infrastructure.system_clock import SystemClock

NOW = datetime(2026, 11, 16, 9, 0).astimezone()


def make_job(job_id: str) -> DownloadJob:
    return DownloadJob(
        job_id=job_id,
        kind=JobKind.DOWNLOAD,
        identification="1710034065",
        password="clave-ficticia",  # pragma: allowlist secret
        date_from=date(2026, 3, 1),
        date_to=date(2026, 3, 31),
        effective_date_from=date(2026, 3, 1),
        effective_date_to=date(2026, 3, 31),
        voucher_types=("01",),
        download_mode=DownloadMode.PENDING,
        created_at=NOW,
    )


def finish(job: DownloadJob) -> None:
    totals = KeyTotals(listed=0, invalid=0, valid=0, downloaded=0, not_authorized=0, missing=0)
    job.start(NOW)
    job.complete(JobSummary(totals=totals, not_downloaded=(), outputs=()), NOW)


@pytest.mark.tc("US-002/TC-022")
def test_registra_el_primer_trabajo_y_lo_devuelve_por_su_id() -> None:
    repository = InMemoryJobRepository()
    job = make_job("a")

    assert repository.register_if_idle(job) is None

    assert repository.get("a") is job
    assert repository.active() is job


@pytest.mark.tc("US-002/TC-022")
def test_un_segundo_trabajo_devuelve_el_activo_y_no_se_registra() -> None:
    repository = InMemoryJobRepository()
    first, second = make_job("a"), make_job("b")
    repository.register_if_idle(first)

    assert repository.register_if_idle(second) is first

    assert repository.get("b") is None
    assert repository.active() is first


@pytest.mark.tc("US-002/TC-022")
@pytest.mark.parametrize(
    "status", [JobStatus.QUEUED, JobStatus.RUNNING, JobStatus.AWAITING_CAPTCHA]
)
def test_los_trabajos_activos_ocupan_el_turno(status: JobStatus) -> None:
    repository = InMemoryJobRepository()
    first = make_job("a")
    repository.register_if_idle(first)
    if status is not JobStatus.QUEUED:
        first.start(NOW)
    if status is JobStatus.AWAITING_CAPTCHA:
        first.request_captcha()

    assert repository.register_if_idle(make_job("b")) is first


@pytest.mark.tc("US-002/TC-025")
@pytest.mark.parametrize("fails", [False, True])
def test_un_trabajo_terminado_libera_el_turno_y_sigue_consultable(fails: bool) -> None:
    repository = InMemoryJobRepository()
    first = make_job("a")
    repository.register_if_idle(first)
    if fails:
        first.start(NOW)
        first.cancel(None, NOW)
    else:
        finish(first)

    assert repository.active() is None
    second = make_job("b")
    assert repository.register_if_idle(second) is None

    assert repository.get("a") is first
    assert repository.active() is second


def test_get_de_un_id_desconocido_devuelve_none() -> None:
    assert InMemoryJobRepository().get("no-existe") is None


def test_solo_un_hilo_consigue_registrar_su_trabajo() -> None:
    repository = InMemoryJobRepository()
    threads_count = 8
    barrier = Barrier(threads_count)
    winners: list[str] = []

    def register(job_id: str) -> None:
        barrier.wait()
        if repository.register_if_idle(make_job(job_id)) is None:
            winners.append(job_id)

    threads = [Thread(target=register, args=(f"job-{i}",)) for i in range(threads_count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(winners) == 1
    active = repository.active()
    assert active is not None
    assert active.job_id == winners[0]


def test_el_reloj_del_sistema_devuelve_fecha_y_hora_locales_con_zona() -> None:
    clock = SystemClock()

    now = clock.now()

    assert now.tzinfo is not None
    assert now.utcoffset() == datetime.now().astimezone().utcoffset()
    assert clock.today() == now.date()
