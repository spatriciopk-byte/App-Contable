"""Pruebas unitarias del caso de uso crear trabajo: validación, un solo trabajo activo y avance."""

from datetime import date
from uuid import UUID

import pytest

from sri_descargas.application.job_errors import JobInProgressError
from sri_descargas.application.use_cases.create_download_job import CreateDownloadJob
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.job_errors import InvalidDownloadRequestError
from sri_descargas.infrastructure.memory.in_memory_job_repository import InMemoryJobRepository
from tests.unit.job_fakes import PASSWORD, FixedClock, RecordingScheduler

VALID = {
    "identification": "1710034065",
    "password": PASSWORD,
    "date_from": "2026-03-01",
    "date_to": "2026-03-31",
    "voucher_types": ["01", "04"],
    "download_mode": None,
}


def build() -> tuple[CreateDownloadJob, InMemoryJobRepository, RecordingScheduler, FixedClock]:
    repository, scheduler, clock = InMemoryJobRepository(), RecordingScheduler(), FixedClock()
    ids = iter(f"job-{n}" for n in range(1, 10))
    use_case = CreateDownloadJob(repository, scheduler, clock, lambda: next(ids))
    return use_case, repository, scheduler, clock


@pytest.mark.tc("US-002/TC-001")
def test_crea_el_trabajo_en_queued_y_lo_entrega_al_programador() -> None:
    use_case, repository, scheduler, clock = build()

    job = use_case.execute(**VALID)  # type: ignore[arg-type]

    assert job.job_id == "job-1"
    assert (job.status, job.kind, job.started_at) == (JobStatus.QUEUED, JobKind.DOWNLOAD, None)
    assert job.created_at == clock.now()
    assert repository.get("job-1") is job
    assert scheduler.scheduled == [job]


def test_el_trabajo_conserva_los_datos_de_la_solicitud() -> None:
    use_case, *_ = build()

    job = use_case.execute(**{**VALID, "download_mode": "ALL"})  # type: ignore[arg-type]

    assert job.identification == "1710034065"
    assert job.password == PASSWORD
    assert job.voucher_types == ("01", "04")
    assert job.download_mode is DownloadMode.ALL
    assert (job.date_from, job.date_to) == (date(2026, 3, 1), date(2026, 3, 31))
    assert job.progress.percentage == 0


@pytest.mark.tc("US-002/TC-050")
def test_el_rango_efectivo_se_recorta_a_hoy_segun_el_reloj() -> None:
    use_case, *_ = build()

    job = use_case.execute(**{**VALID, "date_from": "2026-01-01", "date_to": "2026-11-30"})  # type: ignore[arg-type]

    assert job.date_to == date(2026, 11, 30)
    assert job.effective_date_to == date(2026, 11, 16)


@pytest.mark.tc("US-002/TC-011")
def test_una_solicitud_invalida_no_crea_trabajo_ni_invoca_al_programador() -> None:
    use_case, repository, scheduler, _ = build()

    with pytest.raises(InvalidDownloadRequestError):
        use_case.execute(**{**VALID, "voucher_types": []})  # type: ignore[arg-type]

    assert scheduler.scheduled == []
    assert repository.active() is None


@pytest.mark.tc("US-002/TC-022", "US-002/TC-023")
def test_con_un_trabajo_activo_rechaza_con_su_avance_y_no_crea_otro() -> None:
    use_case, repository, scheduler, clock = build()
    first = use_case.execute(**VALID)  # type: ignore[arg-type]
    first.start(clock.now())
    clock.advance(30)

    with pytest.raises(JobInProgressError) as error:
        use_case.execute(**VALID)  # type: ignore[arg-type]

    snapshot = error.value.active
    assert snapshot.job is first
    assert snapshot.progress.elapsed_seconds == 30
    assert repository.get("job-2") is None
    assert scheduler.scheduled == [first]


@pytest.mark.tc("US-002/TC-024")
def test_un_trabajo_en_cola_tambien_ocupa_el_turno() -> None:
    use_case, *_ = build()
    use_case.execute(**VALID)  # type: ignore[arg-type]

    with pytest.raises(JobInProgressError) as error:
        use_case.execute(**VALID)  # type: ignore[arg-type]

    assert error.value.active.job.status is JobStatus.QUEUED


@pytest.mark.tc("US-002/TC-025")
def test_un_trabajo_terminado_libera_el_turno() -> None:
    use_case, _, scheduler, clock = build()
    first = use_case.execute(**VALID)  # type: ignore[arg-type]
    first.start(clock.now())
    first.cancel(None, clock.now())

    second = use_case.execute(**VALID)  # type: ignore[arg-type]

    assert second.job_id == "job-2"
    assert scheduler.scheduled == [first, second]


def test_el_error_de_trabajo_en_curso_no_expone_la_clave() -> None:
    use_case, *_ = build()
    use_case.execute(**VALID)  # type: ignore[arg-type]

    with pytest.raises(JobInProgressError) as error:
        use_case.execute(**VALID)  # type: ignore[arg-type]

    assert PASSWORD not in repr(error.value) + str(error.value)


def test_sin_generador_de_ids_el_trabajo_recibe_un_uuid_v4() -> None:
    use_case = CreateDownloadJob(InMemoryJobRepository(), RecordingScheduler(), FixedClock())

    job = use_case.execute(**VALID)  # type: ignore[arg-type]

    assert UUID(job.job_id).version == 4
