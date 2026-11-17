"""Pruebas unitarias de la ejecución del trabajo: estados finales, errores y clave descartada."""

from threading import Event

import pytest

from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.application.use_cases.create_download_job import CreateDownloadJob
from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.job_outcome_enum import JobOutcome
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import JobSummary, NotDownloadedKey, Progress
from sri_descargas.infrastructure.memory.in_memory_job_repository import InMemoryJobRepository
from sri_descargas.infrastructure.memory.in_memory_key_state_repository import (
    InMemoryKeyStateRepository,
)
from tests.unit.job_fakes import PASSWORD, FixedClock, RecordingScheduler, ScriptedRunner, summary
from tests.unit.test_download_job import make_job


def run(runner: ScriptedRunner, clock: FixedClock | None = None) -> tuple[DownloadJob, FixedClock]:
    clock = clock or FixedClock()
    job = make_job()
    RunDownloadJob(runner, clock).execute(job, Event())
    return job, clock


@pytest.mark.tc("US-002/TC-031")
def test_un_runner_que_termina_deja_el_trabajo_completed_con_su_resumen() -> None:
    runner = ScriptedRunner(result=summary())

    job, _ = run(runner)

    assert (job.status, job.outcome) == (JobStatus.COMPLETED, JobOutcome.COMPLETED)
    assert job.started_at is not None
    assert job.summary == summary()
    assert job.progress.step is ProgressStep.FINISHED


@pytest.mark.tc("US-002/TC-036")
def test_con_claves_faltantes_el_resultado_es_completed_with_missing() -> None:
    job, _ = run(ScriptedRunner(result=summary(missing=2)))

    assert job.outcome is JobOutcome.COMPLETED_WITH_MISSING


@pytest.mark.tc("US-002/TC-032")
def test_el_runner_informa_el_progreso_y_el_captcha_por_el_reportero() -> None:
    states: list[JobStatus] = []

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        states.append(job.status)
        reporter.report(Progress.initial().with_step(ProgressStep.LOGGING_IN, "Iniciando sesión"))
        reporter.awaiting_captcha()
        states.append(job.status)
        reporter.captcha_resolved()
        states.append(job.status)

    job, _ = run(ScriptedRunner(script))

    assert states == [JobStatus.RUNNING, JobStatus.AWAITING_CAPTCHA, JobStatus.RUNNING]
    assert job.status is JobStatus.COMPLETED


def test_al_entrar_en_la_descarga_de_xml_se_marca_el_inicio_de_ese_paso() -> None:
    clock = FixedClock()
    marks: list[object] = []

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        clock.advance(10)
        reporter.report(Progress.initial().with_step(ProgressStep.DOWNLOADING_XML, "XML"))
        marks.append(job.downloading_started_at)
        clock.advance(10)
        reporter.report(Progress.initial().with_step(ProgressStep.DOWNLOADING_XML, "XML"))
        marks.append(job.downloading_started_at)

    run(ScriptedRunner(script), clock)

    assert marks[0] is not None
    assert marks[0] == marks[1]


@pytest.mark.tc("US-002/TC-039")
@pytest.mark.parametrize(
    "code",
    [ErrorCode.SRI_UNAVAILABLE, ErrorCode.STORAGE_ERROR, ErrorCode.INTERNAL_ERROR],
)
def test_un_fallo_del_runner_deja_el_trabajo_failed_con_su_codigo_y_mensaje(
    code: ErrorCode,
) -> None:
    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        raise JobFailedError(code, "No se pudo completar la descarga.")

    job, _ = run(ScriptedRunner(script))

    assert job.status is JobStatus.FAILED
    assert job.error is not None
    assert (job.error.code, job.error.message) == (code, "No se pudo completar la descarga.")
    assert job.outcome is None


@pytest.mark.tc("US-002/TC-039")
def test_un_error_inesperado_del_runner_es_internal_error_sin_exponer_el_detalle() -> None:
    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        raise RuntimeError(f"fallo interno con la clave {PASSWORD}")

    job, _ = run(ScriptedRunner(script))

    assert job.status is JobStatus.FAILED
    assert job.error is not None
    assert job.error.code is ErrorCode.INTERNAL_ERROR
    assert PASSWORD not in job.error.message
    assert "error interno" in job.error.message.lower()


@pytest.mark.tc("US-002/TC-043")
@pytest.mark.parametrize("fails", [False, True])
def test_la_clave_se_descarta_al_terminar_aunque_el_trabajo_falle(fails: bool) -> None:
    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        assert job.password == PASSWORD
        if fails:
            raise RuntimeError("falla")

    job, _ = run(ScriptedRunner(script))

    assert job.password is None
    assert PASSWORD not in repr(job)


def test_el_runner_recibe_el_trabajo_y_una_senal_de_cancelacion_sin_activar() -> None:
    runner = ScriptedRunner()

    job, _ = run(runner)

    assert runner.calls[0][0] is job
    assert not runner.calls[0][1].is_set()


@pytest.mark.tc("US-002/TC-044")
def test_cambiar_el_ejecutor_no_modifica_el_ciclo_de_vida() -> None:
    def failing(job: DownloadJob, reporter: ProgressReporter) -> None:
        raise JobFailedError(ErrorCode.SRI_UNAVAILABLE, "El portal no está disponible.")

    ok_job, _ = run(ScriptedRunner())
    failed_job, _ = run(ScriptedRunner(failing))

    assert (ok_job.status, failed_job.status) == (JobStatus.COMPLETED, JobStatus.FAILED)


@pytest.mark.tc("US-002/TC-062", "US-002/TC-063")
@pytest.mark.parametrize(
    ("requested", "received"),
    [
        (None, DownloadMode.PENDING),
        ("PENDING", DownloadMode.PENDING),
        ("FAILED_ONLY", DownloadMode.FAILED_ONLY),
        ("ALL", DownloadMode.ALL),
    ],
)
def test_el_ejecutor_recibe_el_modo_solicitado_o_pending_si_se_omite(
    requested: str | None, received: DownloadMode
) -> None:
    clock = FixedClock()
    scheduler = RecordingScheduler()
    create = CreateDownloadJob(InMemoryJobRepository(), scheduler, clock)
    create.execute(
        identification="1710034065",
        password=PASSWORD,
        date_from="2026-03-01",
        date_to="2026-03-31",
        voucher_types=["01"],
        download_mode=requested,
    )
    seen: list[DownloadMode] = []

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        seen.append(job.download_mode)

    RunDownloadJob(ScriptedRunner(script), clock).execute(scheduler.scheduled[0], Event())

    assert seen == [received]


def test_si_se_pide_cancelar_el_trabajo_queda_cancelled_con_lo_procesado() -> None:
    cancel = Event()
    cancel.set()
    job = make_job()

    RunDownloadJob(ScriptedRunner(result=summary(missing=4)), FixedClock()).execute(job, cancel)

    assert job.status is JobStatus.CANCELLED
    assert job.summary == summary(missing=4)
    assert job.password is None


def test_si_el_trabajo_ya_se_cancelo_desde_fuera_el_runner_no_lo_modifica() -> None:
    cancel = Event()
    job = make_job()

    def script(running: DownloadJob, reporter: ProgressReporter) -> None:
        running.cancel(None, FixedClock().now())
        cancel.set()

    RunDownloadJob(ScriptedRunner(script), FixedClock()).execute(job, cancel)

    assert job.status is JobStatus.CANCELLED
    assert job.summary == JobSummary.empty()


def test_al_terminar_se_guardan_las_claves_sin_descargar_para_reintentarlas() -> None:
    keys = InMemoryKeyStateRepository()
    job = make_job()
    missing = NotDownloadedKey(
        access_key="1" * 49,
        voucher_type="01",
        issue_date=None,
        status=KeyFinalStatus.MISSING,
        reason=None,
        sri_message=None,
        attempts=1,
    )
    result = JobSummary(totals=summary(missing=1).totals, not_downloaded=(missing,), outputs=())

    RunDownloadJob(ScriptedRunner(result=result), FixedClock(), keys).execute(job, Event())

    assert keys.missing_keys(job.job_id) == (missing,)
