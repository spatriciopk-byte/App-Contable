"""Pruebas unitarias de la ejecución del trabajo: estados finales, errores y clave descartada."""

from threading import Event

import pytest

from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.job_outcome_enum import JobOutcome
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import Progress
from tests.unit.job_fakes import PASSWORD, FixedClock, ScriptedRunner, summary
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
