"""Pruebas unitarias del ejecutor real ante cancelación, parada del servidor y errores."""

import threading
from pathlib import Path
from threading import Event

from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.authorization_response import CountedAuthorization
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.infrastructure.background_job_executor import BackgroundJobExecutor
from tests.unit.job_fakes import PASSWORD, FixedClock
from tests.unit.real_runner_support import (
    AUTHORIZED,
    Harness,
    MemoryStore,
    march_key,
)
from tests.unit.test_download_job import make_job

_K1, _K2, _K3 = march_key(5, 1), march_key(10, 2), march_key(20, 3)
_RUC = make_job().identification


def _execute(harness: Harness, job: DownloadJob | None = None) -> DownloadJob:
    """Ejecuta el trabajo con el caso de uso real, como lo haría el ejecutor en segundo plano."""
    job = job or make_job()
    RunDownloadJob(harness.runner, FixedClock()).execute(job, harness.cancel)
    return job


def test_a_cancellation_leaves_the_job_cancelled_with_what_was_downloaded(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2, _K3], cancel_after_authorizations=1)

    job = _execute(harness)

    assert job.status is JobStatus.CANCELLED
    assert job.summary is not None
    assert job.summary.totals.downloaded == 1
    assert harness.key_states.state_of(_RUC, _K1) is KeyFinalStatus.DOWNLOADED


def test_the_browser_is_closed_after_a_cancellation(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2], cancel_during_listing=True)

    _execute(harness)

    assert harness.log.events == ["open", "list", "close"]


def test_a_cancelled_job_can_be_resumed_and_only_downloads_the_rest(tmp_path: Path) -> None:
    first = Harness(tmp_path, [_K1, _K2, _K3], cancel_after_authorizations=1)
    _execute(first)
    second = Harness(tmp_path, [_K1, _K2, _K3], key_states=first.key_states, store=first.store)

    job = _execute(second)

    assert second.authorization.calls == [_K2, _K3]
    assert job.status is JobStatus.COMPLETED
    assert job.summary is not None
    assert job.summary.totals.downloaded == 3


def test_a_storage_error_fails_the_job_keeping_the_keys_already_downloaded(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2, _K3], store=MemoryStore(fail_from=2))

    job = _execute(harness)

    assert job.status is JobStatus.FAILED
    assert job.error is not None
    assert job.error.code is ErrorCode.STORAGE_ERROR
    assert job.error.message
    assert harness.key_states.state_of(_RUC, _K1) is KeyFinalStatus.DOWNLOADED
    assert job.summary is not None
    assert job.summary.totals.downloaded == 1
    assert job.summary.totals.valid == 1


def test_the_browser_is_closed_and_the_password_discarded_after_a_storage_error(
    tmp_path: Path,
) -> None:
    harness = Harness(tmp_path, [_K1, _K2], store=MemoryStore(fail_from=1))

    job = _execute(harness)

    assert harness.log.events[:3] == ["open", "list", "close"]
    assert job.password is None


def test_a_rejected_login_fails_the_job_and_leaves_no_download(tmp_path: Path) -> None:
    error = JobFailedError(ErrorCode.SRI_CREDENTIALS_REJECTED, "Credenciales rechazadas.")
    harness = Harness(tmp_path, [_K1], session_error=error)

    job = _execute(harness)

    assert job.status is JobStatus.FAILED
    assert job.error is not None
    assert job.error.code is ErrorCode.SRI_CREDENTIALS_REJECTED
    assert harness.authorization.calls == []
    assert job.password is None


def test_a_failure_while_listing_still_closes_the_browser(tmp_path: Path) -> None:
    error = JobFailedError(ErrorCode.SRI_UNAVAILABLE, "El portal no respondió.")
    harness = Harness(tmp_path, [_K1], listing_error=error)

    job = _execute(harness)

    assert job.error is not None
    assert job.error.code is ErrorCode.SRI_UNAVAILABLE
    assert harness.log.events == ["open", "list", "close"]


def test_an_unexpected_error_while_downloading_becomes_an_internal_error(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1], responses={_K1: RuntimeError(f"fallo con {PASSWORD}")})

    job = _execute(harness)

    assert job.status is JobStatus.FAILED
    assert job.error is not None
    assert job.error.code is ErrorCode.INTERNAL_ERROR
    assert PASSWORD not in job.error.message


def test_a_server_shutdown_cancels_the_running_job_and_keeps_the_downloaded_keys(
    tmp_path: Path,
) -> None:
    harness = Harness(tmp_path, [_K1, _K2, _K3])
    started, gate = Event(), Event()

    class Blocking:
        """Consulta que se detiene en la primera clave hasta que llega la parada."""

        def __init__(self) -> None:
            self.calls: list[str] = []

        def authorize_counted(self, access_key: str) -> CountedAuthorization:
            self.calls.append(access_key)
            started.set()
            gate.wait(timeout=5)
            return CountedAuthorization(AUTHORIZED, 1)

    blocking = Blocking()
    harness.download._authorization = blocking  # noqa: SLF001
    executor = BackgroundJobExecutor(RunDownloadJob(harness.runner, FixedClock()))
    job = make_job()
    executor.schedule(job)
    assert started.wait(timeout=5)

    threading.Timer(0.05, gate.set).start()
    executor.shutdown()

    assert job.status is JobStatus.CANCELLED
    assert harness.log.events[:3] == ["open", "list", "close"]
    assert harness.key_states.state_of(_RUC, blocking.calls[0]) is KeyFinalStatus.DOWNLOADED
    assert len(blocking.calls) < 3
