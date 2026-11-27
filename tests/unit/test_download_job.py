"""Pruebas unitarias del trabajo de descarga: transiciones, resultado y descarte de la clave."""

from datetime import UTC, date, datetime

import pytest

from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.job_outcome_enum import JobOutcome
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_errors import InvalidJobTransitionError, JobFailedError
from sri_descargas.domain.job_models import JobError, JobSummary, KeyTotals, Progress

NOW = datetime(2026, 11, 16, 9, 0, tzinfo=UTC)
LATER = datetime(2026, 11, 16, 9, 5, tzinfo=UTC)
PASSWORD = "Cl4ve-F1ctic1a"  # pragma: allowlist secret
FINAL_STATUSES = (JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED)


def make_job(kind: JobKind = JobKind.DOWNLOAD) -> DownloadJob:
    return DownloadJob(
        job_id="3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
        kind=kind,
        identification="1710034065",
        password=PASSWORD,
        date_from=date(2026, 3, 1),
        date_to=date(2026, 3, 31),
        effective_date_from=date(2026, 3, 1),
        effective_date_to=date(2026, 3, 31),
        voucher_types=("01",),
        download_mode=DownloadMode.PENDING,
        created_at=NOW,
    )


def make_summary(missing: int = 0) -> JobSummary:
    totals = KeyTotals(
        listed=10, invalid=0, valid=10, downloaded=10 - missing, not_authorized=0, missing=missing
    )
    return JobSummary(totals=totals, not_downloaded=(), outputs=())


def to_status(job: DownloadJob, target: JobStatus) -> DownloadJob:
    """Lleva un trabajo nuevo hasta el estado indicado por el camino válido más corto."""
    if target is JobStatus.QUEUED:
        return job
    job.start(NOW)
    if target is JobStatus.AWAITING_CAPTCHA:
        job.request_captcha()
    elif target is JobStatus.COMPLETED:
        job.complete(make_summary(), LATER)
    elif target is JobStatus.FAILED:
        job.fail(JobError(ErrorCode.INTERNAL_ERROR, "Falló"), None, LATER)
    elif target is JobStatus.CANCELLED:
        job.cancel(None, LATER)
    return job


@pytest.mark.tc("US-002/TC-031")
def test_ciclo_queued_running_completed() -> None:
    job = make_job()
    assert (job.status, job.started_at, job.outcome) == (JobStatus.QUEUED, None, None)

    job.start(NOW)
    assert (job.status, job.started_at) == (JobStatus.RUNNING, NOW)

    summary = make_summary()
    job.complete(summary, LATER)

    assert job.status is JobStatus.COMPLETED
    assert (job.outcome, job.finished_at, job.summary) == (JobOutcome.COMPLETED, LATER, summary)
    assert job.error is None


@pytest.mark.tc("US-002/TC-032")
def test_captcha_pasa_a_awaiting_captcha_y_vuelve_a_running() -> None:
    job = to_status(make_job(), JobStatus.RUNNING)

    job.request_captcha()
    assert job.status is JobStatus.AWAITING_CAPTCHA
    job.resume_after_captcha()

    assert job.status is JobStatus.RUNNING


@pytest.mark.tc("US-002/TC-033")
def test_running_pasa_a_failed_con_su_error() -> None:
    job = to_status(make_job(), JobStatus.RUNNING)
    error = JobError(ErrorCode.SRI_UNAVAILABLE, "El SRI no está disponible.")

    job.fail(error, None, LATER)

    assert (job.status, job.error, job.finished_at) == (JobStatus.FAILED, error, LATER)
    assert job.outcome is None


@pytest.mark.tc("US-002/TC-034")
@pytest.mark.parametrize("final", FINAL_STATUSES)
def test_un_estado_final_no_admite_transiciones(final: JobStatus) -> None:
    job = to_status(make_job(), final)
    assert job.status.is_final

    for action in (
        lambda: job.start(NOW),
        job.request_captcha,
        job.resume_after_captcha,
        lambda: job.complete(make_summary(), LATER),
        lambda: job.fail(JobError(ErrorCode.INTERNAL_ERROR, "x"), None, LATER),
        lambda: job.cancel(None, LATER),
    ):
        with pytest.raises(InvalidJobTransitionError):
            action()
    assert job.status is final


@pytest.mark.tc("US-002/TC-031")
def test_queued_puede_cancelarse_sin_hora_de_inicio() -> None:
    job = make_job()

    job.cancel(None, LATER)

    assert (job.status, job.started_at, job.finished_at) == (JobStatus.CANCELLED, None, LATER)


@pytest.mark.parametrize(
    "start",
    [JobStatus.QUEUED, JobStatus.AWAITING_CAPTCHA],
)
def test_solo_se_pasa_a_awaiting_captcha_desde_running(start: JobStatus) -> None:
    job = to_status(make_job(), start)

    with pytest.raises(InvalidJobTransitionError):
        job.request_captcha()


def test_no_se_completa_ni_falla_un_trabajo_en_cola() -> None:
    job = make_job()

    with pytest.raises(InvalidJobTransitionError):
        job.complete(make_summary(), LATER)
    with pytest.raises(InvalidJobTransitionError):
        job.fail(JobError(ErrorCode.INTERNAL_ERROR, "x"), None, LATER)
    assert job.status is JobStatus.QUEUED


def test_no_se_reanuda_un_trabajo_que_no_espera_captcha() -> None:
    job = to_status(make_job(), JobStatus.RUNNING)

    with pytest.raises(InvalidJobTransitionError):
        job.resume_after_captcha()


@pytest.mark.tc("US-002/TC-036")
def test_outcome_completed_with_missing_si_hay_claves_faltantes() -> None:
    job = to_status(make_job(), JobStatus.RUNNING)

    job.complete(make_summary(missing=2), LATER)

    assert job.outcome is JobOutcome.COMPLETED_WITH_MISSING


@pytest.mark.tc("US-002/TC-037")
def test_resumen_sin_claves_deja_outcome_completed() -> None:
    job = to_status(make_job(), JobStatus.RUNNING)
    totals = KeyTotals(listed=0, invalid=0, valid=0, downloaded=0, not_authorized=0, missing=0)

    job.complete(JobSummary(totals=totals, not_downloaded=(), outputs=()), LATER)

    assert (job.outcome, job.summary.totals.listed if job.summary else None) == (
        JobOutcome.COMPLETED,
        0,
    )


@pytest.mark.tc("US-002/TC-038", "US-002/TC-040")
@pytest.mark.parametrize("status", list(JobStatus))
def test_outcome_y_error_solo_existen_en_su_estado(status: JobStatus) -> None:
    job = to_status(make_job(), status)

    assert (job.outcome is not None) == (status is JobStatus.COMPLETED)
    assert (job.error is not None) == (status is JobStatus.FAILED)
    assert (job.summary is not None) == status.is_final


@pytest.mark.tc("US-002/TC-043")
@pytest.mark.parametrize("final", FINAL_STATUSES)
def test_la_clave_se_descarta_al_llegar_a_un_estado_final(final: JobStatus) -> None:
    job = to_status(make_job(), JobStatus.RUNNING)
    assert job.password == PASSWORD

    job = to_status(make_job(), final)

    assert job.password is None
    assert PASSWORD not in repr(job)


@pytest.mark.tc("US-002/TC-043")
def test_el_error_de_un_trabajo_fallido_no_repite_la_clave() -> None:
    job = to_status(make_job(), JobStatus.RUNNING)

    job.fail(
        JobError(ErrorCode.SRI_CREDENTIALS_REJECTED, "El SRI rechazó las credenciales."),
        None,
        LATER,
    )

    assert job.error is not None
    assert PASSWORD not in job.error.message


def test_la_clave_no_aparece_en_la_representacion_del_trabajo() -> None:
    assert PASSWORD not in repr(make_job())


@pytest.mark.parametrize(
    "code",
    [ErrorCode.INVALID_PARAMETERS, ErrorCode.JOB_NOT_FOUND, ErrorCode.TOKEN_INVALID],
)
def test_un_trabajo_solo_falla_con_codigos_de_ejecucion(code: ErrorCode) -> None:
    job = to_status(make_job(), JobStatus.RUNNING)

    with pytest.raises(InvalidJobTransitionError):
        job.fail(JobError(code, "x"), None, LATER)
    assert job.status is JobStatus.RUNNING


@pytest.mark.parametrize(
    ("kind", "status", "code"),
    [
        (JobKind.DOWNLOAD, JobStatus.RUNNING, ErrorCode.CAPTCHA_TIMEOUT),
        (JobKind.DOWNLOAD, JobStatus.AWAITING_CAPTCHA, ErrorCode.SRI_UNAVAILABLE),
    ],
)
def test_captcha_timeout_solo_falla_desde_awaiting_captcha(
    kind: JobKind, status: JobStatus, code: ErrorCode
) -> None:
    job = to_status(make_job(kind), status)

    with pytest.raises(InvalidJobTransitionError):
        job.fail(JobError(code, "x"), None, LATER)


def test_captcha_timeout_falla_el_trabajo_que_espera_captcha() -> None:
    job = to_status(make_job(), JobStatus.AWAITING_CAPTCHA)

    job.fail(JobError(ErrorCode.CAPTCHA_TIMEOUT, "Tiempo agotado."), None, LATER)

    assert job.status is JobStatus.FAILED


def test_un_reintento_no_usa_el_portal() -> None:
    job = to_status(make_job(JobKind.RETRY), JobStatus.RUNNING)

    with pytest.raises(InvalidJobTransitionError):
        job.request_captcha()
    for code in (ErrorCode.SRI_CREDENTIALS_REJECTED, ErrorCode.CAPTCHA_TIMEOUT):
        with pytest.raises(InvalidJobTransitionError):
            job.fail(JobError(code, "x"), None, LATER)


@pytest.mark.parametrize(
    ("kind", "uses_portal"),
    [(JobKind.DOWNLOAD, True), (JobKind.RETRY, False), (JobKind.LISTING, False)],
)
def test_only_a_download_job_uses_the_portal(kind: JobKind, uses_portal: bool) -> None:
    assert make_job(kind).uses_portal is uses_portal


def test_a_listing_job_never_asks_for_a_captcha_nor_fails_with_portal_errors() -> None:
    job = to_status(make_job(JobKind.LISTING), JobStatus.RUNNING)

    with pytest.raises(InvalidJobTransitionError):
        job.request_captcha()
    for code in (ErrorCode.SRI_CREDENTIALS_REJECTED, ErrorCode.CAPTCHA_TIMEOUT):
        with pytest.raises(InvalidJobTransitionError):
            job.fail(JobError(code, "x"), None, LATER)


def test_a_listing_job_can_fail_with_a_storage_error() -> None:
    job = to_status(make_job(JobKind.LISTING), JobStatus.RUNNING)

    job.fail(JobError(ErrorCode.STORAGE_ERROR, "Disco lleno."), None, LATER)

    assert job.status is JobStatus.FAILED


def test_a_job_carries_no_keys_unless_it_is_given_them() -> None:
    job = make_job()

    assert (job.keys_to_query, job.invalid_keys) == ((), ())


def test_el_progreso_inicial_es_cero_y_se_puede_reemplazar() -> None:
    job = make_job()
    assert job.progress == Progress.initial()
    assert (job.progress.step, job.progress.percentage, job.progress.total) == (
        ProgressStep.WAITING,
        0,
        None,
    )

    update = Progress.initial().with_step(ProgressStep.LOGGING_IN, "Iniciando sesión")
    job.update_progress(update)

    assert job.progress.step is ProgressStep.LOGGING_IN


def test_el_progreso_no_se_actualiza_en_un_estado_final() -> None:
    job = to_status(make_job(), JobStatus.COMPLETED)

    with pytest.raises(InvalidJobTransitionError):
        job.update_progress(Progress.initial())


@pytest.mark.parametrize(
    "status", [JobStatus.QUEUED, JobStatus.RUNNING, JobStatus.AWAITING_CAPTCHA]
)
def test_los_estados_activos_ocupan_el_turno(status: JobStatus) -> None:
    assert status.is_active
    assert not status.is_final


def test_el_fallo_de_ejecucion_lleva_su_codigo_y_su_mensaje() -> None:
    failure = JobFailedError(ErrorCode.STORAGE_ERROR, "No se pudo escribir en la carpeta.")

    assert failure.code is ErrorCode.STORAGE_ERROR
    assert failure.message == "No se pudo escribir en la carpeta."
    assert str(failure) == failure.message


@pytest.mark.parametrize("final", FINAL_STATUSES)
def test_el_estado_final_se_asigna_al_ultimo_para_no_exponer_un_trabajo_incompleto(
    final: JobStatus,
) -> None:
    observed: list[tuple[JobStatus, bool]] = []

    class SpyJob(DownloadJob):
        def __setattr__(self, name: str, value: object) -> None:
            if name == "status" and value is final:
                complete = self.summary is not None and self.password is None
                if final is JobStatus.COMPLETED:
                    complete = complete and self.outcome is not None
                if final is JobStatus.FAILED:
                    complete = complete and self.error is not None
                observed.append((final, complete))
            super().__setattr__(name, value)

    base = make_job()
    job = SpyJob(**{f: getattr(base, f) for f in base.__dataclass_fields__})
    to_status(job, final)

    assert observed == [(final, True)]
