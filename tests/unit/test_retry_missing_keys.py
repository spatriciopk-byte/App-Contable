"""Pruebas unitarias del reintento: solo claves FALTANTE, sin clave del SRI y con sus rechazos."""

import inspect

import pytest

from sri_descargas.application.job_errors import (
    JobInProgressError,
    JobNotFoundError,
    JobNotRetryableError,
)
from sri_descargas.application.use_cases.retry_missing_keys import RetryMissingKeys
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_models import NotDownloadedKey
from sri_descargas.infrastructure.memory.in_memory_job_repository import InMemoryJobRepository
from sri_descargas.infrastructure.memory.in_memory_key_state_repository import (
    InMemoryKeyStateRepository,
)
from tests.unit.job_fakes import PASSWORD, FixedClock, RecordingScheduler
from tests.unit.test_download_job import make_job, to_status

OTHER_JOB_ID = "11111111-2222-4333-8444-555555555555"


def key(number: int, status: KeyFinalStatus) -> NotDownloadedKey:
    return NotDownloadedKey(
        access_key=f"{number:049d}",
        voucher_type="01",
        issue_date=None,
        status=status,
        reason=None,
        sri_message=None,
        attempts=1,
    )


MIXED_KEYS = (
    key(1, KeyFinalStatus.MISSING),
    key(2, KeyFinalStatus.NOT_AUTHORIZED),
    key(3, KeyFinalStatus.INVALID),
    key(4, KeyFinalStatus.MISSING),
)


class Setup:
    def __init__(self, status: JobStatus = JobStatus.COMPLETED) -> None:
        """Arma los registros y un trabajo origen en el estado indicado."""
        self.jobs = InMemoryJobRepository()
        self.keys = InMemoryKeyStateRepository()
        self.scheduler = RecordingScheduler()
        self.source = to_status(make_job(), status)
        self.jobs.register_if_idle(self.source)
        self.retry = RetryMissingKeys(
            self.jobs, self.keys, self.scheduler, FixedClock(), lambda: OTHER_JOB_ID
        )


def test_el_reintento_crea_un_trabajo_retry_con_solo_las_claves_faltante() -> None:
    setup = Setup()
    setup.keys.record(setup.source.job_id, MIXED_KEYS)

    job = setup.retry.execute(setup.source.job_id)

    assert job.job_id == OTHER_JOB_ID
    assert (job.kind, job.retry_of) == (JobKind.RETRY, setup.source.job_id)
    assert job.status is JobStatus.QUEUED
    assert job.keys_to_query == (f"{1:049d}", f"{4:049d}")  # 0 consultas a las demás
    assert job.download_mode is DownloadMode.FAILED_ONLY
    assert setup.scheduler.scheduled == [job]


def test_el_reintento_conserva_cliente_y_rango_sin_reabrir_el_trabajo_original() -> None:
    setup = Setup()
    setup.keys.record(setup.source.job_id, MIXED_KEYS)

    job = setup.retry.execute(setup.source.job_id)

    assert job.identification == setup.source.identification
    assert (job.date_from, job.date_to) == (setup.source.date_from, setup.source.date_to)
    assert job.voucher_types == setup.source.voucher_types
    assert setup.source.status is JobStatus.COMPLETED


def test_el_reintento_no_pide_ni_guarda_la_clave_del_sri() -> None:
    setup = Setup()
    setup.keys.record(setup.source.job_id, MIXED_KEYS)

    job = setup.retry.execute(setup.source.job_id)

    assert "password" not in inspect.signature(RetryMissingKeys.execute).parameters
    assert job.password is None
    assert PASSWORD not in repr(job)


@pytest.mark.parametrize("status", [JobStatus.FAILED, JobStatus.CANCELLED])
def test_se_puede_reintentar_un_trabajo_fallido_o_cancelado_con_faltantes(
    status: JobStatus,
) -> None:
    setup = Setup(status)
    setup.keys.record(setup.source.job_id, MIXED_KEYS)

    assert setup.retry.execute(setup.source.job_id).kind is JobKind.RETRY


@pytest.mark.parametrize(
    "recorded",
    [(), (key(2, KeyFinalStatus.NOT_AUTHORIZED), key(3, KeyFinalStatus.INVALID))],
)
def test_sin_claves_faltante_el_reintento_no_es_posible(
    recorded: tuple[NotDownloadedKey, ...],
) -> None:
    setup = Setup()
    setup.keys.record(setup.source.job_id, recorded)

    with pytest.raises(JobNotRetryableError):
        setup.retry.execute(setup.source.job_id)

    assert setup.scheduler.scheduled == []


def test_un_trabajo_desconocido_lanza_job_not_found() -> None:
    with pytest.raises(JobNotFoundError):
        Setup().retry.execute("no-existe")


def test_si_el_trabajo_aun_no_termino_se_rechaza_con_su_avance() -> None:
    setup = Setup(JobStatus.RUNNING)

    with pytest.raises(JobInProgressError) as error:
        setup.retry.execute(setup.source.job_id)

    assert error.value.active.job is setup.source


def test_con_otro_trabajo_en_curso_se_rechaza_con_el_avance_del_activo() -> None:
    setup = Setup()
    setup.keys.record(setup.source.job_id, MIXED_KEYS)
    active: DownloadJob = make_job()
    active.job_id = "99999999-2222-4333-8444-555555555555"
    setup.jobs.register_if_idle(active)

    with pytest.raises(JobInProgressError) as error:
        setup.retry.execute(setup.source.job_id)

    assert error.value.active.job is active
    assert setup.scheduler.scheduled == []
