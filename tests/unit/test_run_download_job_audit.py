"""Pruebas unitarias del registro en la bitácora al ejecutar un trabajo: inicio y fin siempre."""

from threading import Event

import pytest

from sri_descargas.application.ports.job_runner import (
    CancelSignal,
    ProgressReporter,
    StepRecordingReporter,
)
from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.enums.run_result_enum import RunResult
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import JobSummary, Progress
from tests.unit.job_fakes import FixedClock, RecordingAuditLog, ScriptedRunner, summary
from tests.unit.test_download_job import make_job


def _run(runner: object, audit: RecordingAuditLog, cancel: Event | None = None) -> DownloadJob:
    job = make_job()
    RunDownloadJob(runner, FixedClock(), audit_log=audit).execute(job, cancel or Event())  # type: ignore[arg-type]
    return job


def test_a_successful_run_opens_the_run_and_closes_it_as_exitoso() -> None:
    audit = RecordingAuditLog()

    _run(ScriptedRunner(result=summary()), audit)

    assert audit.started == ["1710034065"]
    assert audit.finished == [("a3f9c2d1", RunResult.SUCCESS, None)]


def test_the_last_step_reached_is_reported_in_the_end_event() -> None:
    audit = RecordingAuditLog()

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        reporter.report(Progress.initial().with_step(ProgressStep.FETCHING_LISTINGS, "Listando"))

    _run(ScriptedRunner(script=script), audit)

    assert audit.finished[0][2] == "p02 fetching-listings"


def test_a_controlled_failure_closes_the_run_as_fallido() -> None:
    audit = RecordingAuditLog()

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        raise JobFailedError(ErrorCode.SRI_UNAVAILABLE, "El SRI no responde")

    job = _run(ScriptedRunner(script=script), audit)

    assert job.status is JobStatus.FAILED
    assert audit.finished[0][1] is RunResult.FAILED


def test_an_unexpected_error_closes_the_run_as_fallido() -> None:
    audit = RecordingAuditLog()

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        raise RuntimeError("fallo")

    _run(ScriptedRunner(script=script), audit)

    assert audit.finished[0][1] is RunResult.FAILED


def test_a_cancelled_run_closes_as_interrumpido() -> None:
    audit = RecordingAuditLog()
    cancel = Event()
    cancel.set()

    job = _run(ScriptedRunner(result=summary(missing=1)), audit, cancel)

    assert job.status is JobStatus.CANCELLED
    assert audit.finished[0][1] is RunResult.INTERRUPTED


def test_the_end_event_is_written_even_if_the_run_is_aborted() -> None:
    audit = RecordingAuditLog()

    class Aborting:
        def run(
            self, job: DownloadJob, reporter: ProgressReporter, cancel: CancelSignal
        ) -> JobSummary:
            raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        _run(Aborting(), audit)

    assert audit.finished[0][1] is RunResult.INTERRUPTED


def test_a_log_that_cannot_write_does_not_break_the_job() -> None:
    audit = RecordingAuditLog(fail_on_start=True)

    job = _run(ScriptedRunner(result=summary()), audit)

    assert job.status is JobStatus.COMPLETED
    assert audit.finished == []


def test_without_audit_log_the_job_runs_as_before() -> None:
    job = make_job()

    RunDownloadJob(ScriptedRunner(result=summary()), FixedClock()).execute(job, Event())

    assert job.status is JobStatus.COMPLETED


def test_the_runner_can_record_its_steps_through_the_reporter() -> None:
    audit = RecordingAuditLog()

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        assert isinstance(reporter, StepRecordingReporter)
        reporter.record_step(5, "descarga-xml", AuditStatus.OK, "20 claves")

    _run(ScriptedRunner(script=script), audit)

    assert audit.recorded == [("a3f9c2d1", 5, "descarga-xml", AuditStatus.OK, "20 claves")]


def test_recording_a_step_without_an_audit_log_does_nothing() -> None:
    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        assert isinstance(reporter, StepRecordingReporter)
        reporter.record_step(5, "descarga-xml", AuditStatus.OK, "20 claves")

    job = make_job()
    RunDownloadJob(ScriptedRunner(script=script), FixedClock()).execute(job, Event())

    assert job.status is JobStatus.COMPLETED
