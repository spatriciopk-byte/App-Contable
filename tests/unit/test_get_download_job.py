"""Pruebas unitarias del caso de uso consultar trabajo: progreso completo y trabajo inexistente."""

from datetime import date

import pytest

from sri_descargas.application.job_errors import JobNotFoundError
from sri_descargas.application.use_cases.create_download_job import CreateDownloadJob
from sri_descargas.application.use_cases.get_download_job import GetDownloadJob
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.infrastructure.memory.in_memory_job_repository import InMemoryJobRepository
from tests.unit.job_fakes import FixedClock, RecordingScheduler, summary


def build() -> tuple[CreateDownloadJob, GetDownloadJob, FixedClock]:
    repository, clock = InMemoryJobRepository(), FixedClock()
    create = CreateDownloadJob(repository, RecordingScheduler(), clock, lambda: "job-1")
    return create, GetDownloadJob(repository, clock), clock


def new_job(create: CreateDownloadJob):  # type: ignore[no-untyped-def]
    return create.execute(
        identification="1710034065",
        password="clave-ficticia",  # pragma: allowlist secret
        date_from="2026-03-01",
        date_to="2026-03-31",
        voucher_types=["01"],
        download_mode=None,
    )


@pytest.mark.tc("US-002/TC-026")
def test_consulta_un_trabajo_en_cola_con_su_progreso_inicial() -> None:
    create, get, _ = build()
    job = new_job(create)

    snapshot = get.execute("job-1")

    assert snapshot.job is job
    assert snapshot.job.status is JobStatus.QUEUED
    assert snapshot.progress.elapsed_seconds is None
    assert snapshot.progress.percentage == 0


@pytest.mark.tc("US-002/TC-026")
def test_el_tiempo_transcurrido_se_calcula_al_consultar() -> None:
    create, get, clock = build()
    job = new_job(create)
    job.start(clock.now())

    clock.advance(45)

    assert get.execute("job-1").progress.elapsed_seconds == 45


@pytest.mark.tc("US-002/TC-029")
def test_un_identificador_desconocido_lanza_job_not_found() -> None:
    _, get, _ = build()

    with pytest.raises(JobNotFoundError):
        get.execute("3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34")


@pytest.mark.tc("US-002/TC-030")
@pytest.mark.parametrize("job_id", ["abc", "123", "", "../x"])
def test_un_identificador_con_formato_no_uuid_tambien_es_inexistente(job_id: str) -> None:
    _, get, _ = build()

    with pytest.raises(JobNotFoundError):
        get.execute(job_id)


@pytest.mark.tc("US-002/TC-035")
def test_un_trabajo_terminado_sigue_consultable_con_su_resumen() -> None:
    create, get, clock = build()
    job = new_job(create)
    job.start(clock.now())
    job.complete(summary(), clock.now())

    snapshot = get.execute("job-1")

    assert snapshot.job.status is JobStatus.COMPLETED
    assert snapshot.job.summary is not None


@pytest.mark.tc("US-002/TC-053")
def test_el_rango_efectivo_no_cambia_si_pasa_la_medianoche() -> None:
    create, get, clock = build()
    create.execute(
        identification="1710034065",
        password="clave-ficticia",  # pragma: allowlist secret
        date_from="2026-11-01",
        date_to="2026-11-30",
        voucher_types=["01"],
        download_mode=None,
    )
    clock.advance(24 * 3600)
    clock.set_today(date(2026, 11, 17))

    snapshot = get.execute("job-1")

    assert snapshot.job.date_to == date(2026, 11, 30)
    assert snapshot.job.effective_date_to == date(2026, 11, 16)
