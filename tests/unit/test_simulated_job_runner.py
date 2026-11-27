"""Pruebas unitarias del ejecutor simulado: recorre los pasos con progreso y respeta cancelar."""

from threading import Event

from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_models import Progress
from sri_descargas.infrastructure.simulation.simulated_job_runner import SimulatedJobRunner
from tests.unit.test_download_job import make_job


class RecordingReporter:
    def __init__(self) -> None:
        """Empieza sin avances registrados."""
        self.reports: list[Progress] = []

    def report(self, progress: Progress) -> None:
        self.reports.append(progress)

    def awaiting_captcha(self) -> None:
        raise AssertionError("el simulado no pide captcha")

    def captcha_resolved(self) -> None:
        raise AssertionError("el simulado no pide captcha")


def test_recorre_los_pasos_y_descarga_todas_las_claves_simuladas() -> None:
    sleeps: list[float] = []
    runner = SimulatedJobRunner(keys=3, tick_seconds=0.5, sleep=sleeps.append)
    reporter = RecordingReporter()

    summary = runner.run(make_job(), reporter, Event())

    steps = [report.step for report in reporter.reports]
    assert steps[:2] == [ProgressStep.LOGGING_IN, ProgressStep.FETCHING_LISTINGS]
    assert steps[-1] is ProgressStep.GENERATING_OUTPUTS
    downloading = [r for r in reporter.reports if r.step is ProgressStep.DOWNLOADING_XML]
    assert [(r.downloaded, r.total, r.remaining) for r in downloading] == [
        (1, 3, 2),
        (2, 3, 1),
        (3, 3, 0),
    ]
    assert downloading[0].current_month == "2026-03"
    assert (summary.totals.listed, summary.totals.downloaded, summary.totals.missing) == (3, 3, 0)
    assert sleeps == [0.5] * 5


def test_si_se_pide_cancelar_se_detiene_y_el_resto_queda_como_faltante() -> None:
    cancel = Event()
    reporter = RecordingReporter()
    runner = SimulatedJobRunner(keys=5, tick_seconds=0, sleep=lambda _: None)
    original_report = reporter.report

    def report_and_cancel(progress: Progress) -> None:
        original_report(progress)
        if progress.downloaded == 2:
            cancel.set()

    reporter.report = report_and_cancel  # type: ignore[method-assign]

    summary = runner.run(make_job(), reporter, cancel)

    assert (summary.totals.downloaded, summary.totals.missing) == (2, 3)


def test_sin_claves_termina_sin_descargar_nada() -> None:
    summary = SimulatedJobRunner(keys=0, tick_seconds=0, sleep=lambda _: None).run(
        make_job(), RecordingReporter(), Event()
    )

    assert (summary.totals.listed, summary.totals.downloaded) == (0, 0)


def test_si_se_cancela_antes_de_empezar_no_informa_ningun_paso() -> None:
    cancel = Event()
    cancel.set()
    reporter = RecordingReporter()

    summary = SimulatedJobRunner(keys=5, tick_seconds=0, sleep=lambda _: None).run(
        make_job(), reporter, cancel
    )

    assert reporter.reports == []
    assert (summary.totals.downloaded, summary.totals.missing) == (0, 5)


def test_un_reintento_no_inicia_sesion_y_consulta_solo_sus_claves() -> None:
    job = make_job(JobKind.RETRY)
    job.keys_to_query = ("a" * 49, "b" * 49)
    reporter = RecordingReporter()

    summary = SimulatedJobRunner(keys=20, tick_seconds=0, sleep=lambda _: None).run(
        job, reporter, Event()
    )

    steps = [report.step for report in reporter.reports]
    assert ProgressStep.LOGGING_IN not in steps
    assert (summary.totals.listed, summary.totals.downloaded, summary.totals.missing) == (2, 2, 0)


def test_a_listing_job_does_not_log_in_and_processes_only_its_keys() -> None:
    job = make_job(JobKind.LISTING)
    job.keys_to_query = ("a" * 49, "b" * 49, "c" * 49)
    reporter = RecordingReporter()

    summary = SimulatedJobRunner(keys=20, tick_seconds=0, sleep=lambda _: None).run(
        job, reporter, Event()
    )

    assert ProgressStep.LOGGING_IN not in [report.step for report in reporter.reports]
    assert summary.totals.listed == 3


def test_las_claves_no_procesadas_al_cancelar_se_informan_como_faltante() -> None:
    cancel = Event()
    cancel.set()

    summary = SimulatedJobRunner(keys=3, tick_seconds=0, sleep=lambda _: None).run(
        make_job(), RecordingReporter(), cancel
    )

    assert [key.status for key in summary.not_downloaded] == [KeyFinalStatus.MISSING] * 3
