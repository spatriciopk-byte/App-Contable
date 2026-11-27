"""Pruebas unitarias del ejecutor real: orquestación con dobles de sesión, listado y descarga."""

from dataclasses import replace
from pathlib import Path
from threading import Event

import pytest

from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_errors import JobFailedError
from tests.unit.job_fakes import PASSWORD
from tests.unit.real_runner_support import (
    NOT_AUTHORIZED,
    Harness,
    invalid_key,
    listing_job,
    march_key,
    retry_job,
)
from tests.unit.test_download_job import make_job

_K1, _K2, _K3 = march_key(5, 1), march_key(10, 2), march_key(20, 3)
_RUC = make_job().identification


@pytest.mark.tc("US-015/TC-016")
def test_a_complete_download_reconciles_every_key(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2, _K3], [invalid_key()], responses={_K3: NOT_AUTHORIZED})

    summary = harness.run()

    totals = summary.totals
    assert (totals.listed, totals.invalid, totals.valid) == (4, 1, 3)
    assert (totals.downloaded, totals.not_authorized, totals.missing) == (2, 1, 0)
    assert [(e.access_key, e.status) for e in summary.not_downloaded] == [
        (_K3, KeyFinalStatus.NOT_AUTHORIZED),
        ("12345", KeyFinalStatus.INVALID),
    ]
    assert summary.not_downloaded[0].reason == "NO AUTORIZADO"


@pytest.mark.tc("US-015/TC-016")
def test_the_browser_session_is_opened_for_the_listing_and_closed_before_the_downloads(
    tmp_path: Path,
) -> None:
    harness = Harness(tmp_path, [_K1, _K2])

    harness.run()

    assert harness.log.events == ["open", "list", "close", "authorize", "authorize"]


def test_the_session_is_opened_with_the_credentials_of_the_job(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1])

    harness.run()

    credentials = harness.session.credentials[0]
    assert (credentials.identification, credentials.password) == (_RUC, PASSWORD)


def test_the_listing_asks_for_the_types_and_the_effective_range_of_the_job(
    tmp_path: Path,
) -> None:
    harness = Harness(tmp_path, [_K1])
    job = make_job()

    harness.run(job)

    assert harness.listings.calls == [
        (_RUC, job.voucher_types, job.effective_date_from, job.effective_date_to)
    ]


def test_progress_goes_from_login_to_listing_to_downloading_to_outputs(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2, _K3])

    harness.run()

    steps = [p.step for p in harness.reporter.progress]
    assert steps[0] is ProgressStep.LOGGING_IN
    assert steps[1] is ProgressStep.FETCHING_LISTINGS
    assert ProgressStep.DOWNLOADING_XML in steps
    assert steps[-1] is ProgressStep.GENERATING_OUTPUTS


def test_the_progress_reports_month_downloaded_total_and_remaining(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2, _K3], responses={_K3: NOT_AUTHORIZED})

    harness.run()

    downloading = [p for p in harness.reporter.progress if p.step is ProgressStep.DOWNLOADING_XML]
    first, last = downloading[0], downloading[-1]
    assert (first.total, first.downloaded, first.remaining) == (3, 0, 3)
    assert (last.total, last.downloaded, last.remaining) == (3, 2, 0)
    assert last.current_month == "2026-03"
    assert last.current_day is not None


def test_each_step_is_recorded_for_the_audit_log_without_the_password(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2])

    harness.run()

    names = [name for _, name, _, _ in harness.reporter.steps]
    assert "descarga-xml" in names
    assert "conciliacion" in names
    assert all(PASSWORD not in detail for *_, detail in harness.reporter.steps)
    assert all(status is not AuditStatus.ERROR for _, _, status, _ in harness.reporter.steps)


def test_the_states_of_the_keys_are_saved_for_the_client(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2, _K3], [invalid_key()], responses={_K3: NOT_AUTHORIZED})

    harness.run()

    states = harness.key_states.states_for(_RUC)
    assert states == {
        _K1: KeyFinalStatus.DOWNLOADED,
        _K2: KeyFinalStatus.DOWNLOADED,
        _K3: KeyFinalStatus.NOT_AUTHORIZED,
        "12345": KeyFinalStatus.INVALID,
    }
    assert harness.key_states.details_for(_RUC)[_K3].reason == "NO AUTORIZADO"


def test_resuming_in_pending_mode_only_queries_what_is_pending(tmp_path: Path) -> None:
    first = Harness(tmp_path, [_K1, _K2], responses={_K2: NOT_AUTHORIZED})
    first.run()
    second = Harness(tmp_path, [_K1, _K2, _K3], key_states=first.key_states, store=first.store)

    summary = second.run()

    assert second.authorization.calls == [_K3]
    assert (summary.totals.downloaded, summary.totals.not_authorized) == (2, 1)
    assert summary.totals.valid == 3
    assert [e.access_key for e in summary.not_downloaded] == [_K2]


def test_failed_only_mode_queries_missing_and_not_authorized_keys(tmp_path: Path) -> None:
    first = Harness(tmp_path, [_K1, _K2], responses={_K2: NOT_AUTHORIZED})
    first.run()
    second = Harness(tmp_path, [_K1, _K2], key_states=first.key_states)

    second.run(replace(make_job(), download_mode=DownloadMode.FAILED_ONLY))

    assert second.authorization.calls == [_K2]


def test_all_mode_queries_every_valid_key(tmp_path: Path) -> None:
    first = Harness(tmp_path, [_K1, _K2])
    first.run()
    second = Harness(tmp_path, [_K1, _K2], key_states=first.key_states)

    second.run(replace(make_job(), download_mode=DownloadMode.ALL))

    assert second.authorization.calls == [_K1, _K2]


def test_a_new_key_that_failed_only_mode_does_not_query_is_not_counted(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1])

    summary = harness.run(replace(make_job(), download_mode=DownloadMode.FAILED_ONLY))

    assert harness.authorization.calls == []
    assert (summary.totals.valid, summary.totals.downloaded) == (0, 0)


def test_a_key_issued_outside_the_requested_range_is_downloaded_and_counted(
    tmp_path: Path,
) -> None:
    from datetime import date

    from tests.unit.access_key_support import make_access_key

    february = make_access_key(date(2026, 2, 27), sequence=9)
    harness = Harness(tmp_path, [_K1, february])

    summary = harness.run()

    assert february in harness.authorization.calls
    assert summary.totals.outside_requested_period == 1
    assert summary.totals.downloaded == 2


def test_the_output_folders_list_the_months_with_downloaded_files(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2])

    summary = harness.run()

    assert [o.month for o in summary.outputs] == ["2026-03"]
    assert summary.outputs[0].directory == str(tmp_path / _RUC / "2026-03")
    assert summary.outputs[0].excel_file is None


def test_a_cancellation_during_the_listing_downloads_nothing(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2], cancel_during_listing=True)

    summary = harness.run()

    assert harness.authorization.calls == []
    assert summary.totals.downloaded == 0


def test_a_cancellation_between_keys_stops_and_keeps_what_was_downloaded(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1, _K2, _K3], cancel_after_authorizations=1)

    summary = harness.run()

    assert harness.authorization.calls == [_K1]
    assert summary.totals.downloaded == 1
    assert harness.key_states.state_of(_RUC, _K1) is KeyFinalStatus.DOWNLOADED
    assert harness.key_states.state_of(_RUC, _K2) is None


def test_a_rejected_login_fails_the_job_without_downloading(tmp_path: Path) -> None:
    error = JobFailedError(ErrorCode.SRI_CREDENTIALS_REJECTED, "Credenciales rechazadas.")
    harness = Harness(tmp_path, [_K1], session_error=error)

    with pytest.raises(JobFailedError) as raised:
        harness.run()

    assert raised.value.code is ErrorCode.SRI_CREDENTIALS_REJECTED
    assert harness.authorization.calls == []


def test_a_job_without_the_sri_password_cannot_run_a_download(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1])

    with pytest.raises(JobFailedError) as raised:
        harness.run(replace(make_job(), password=None))

    assert raised.value.code is ErrorCode.INTERNAL_ERROR
    assert harness.log.events == []


def test_a_retry_never_opens_the_portal_and_only_queries_its_keys(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [])

    summary = harness.run(retry_job([_K1, _K2]))

    assert harness.log.events == ["authorize", "authorize"]
    assert harness.session.credentials == []
    assert harness.listings.calls == []
    assert (summary.totals.valid, summary.totals.downloaded) == (2, 2)


def test_a_retry_updates_the_state_of_the_keys_it_resolves(tmp_path: Path) -> None:
    states_owner = Harness(tmp_path, [])
    states_owner.key_states.record_state(_RUC, _K1, KeyFinalStatus.MISSING)

    harness = Harness(tmp_path, [], key_states=states_owner.key_states)
    harness.run(retry_job([_K1]))

    assert harness.key_states.state_of(_RUC, _K1) is KeyFinalStatus.DOWNLOADED


def test_the_runner_keeps_no_reference_to_the_password(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [_K1])

    summary = harness.run()

    assert PASSWORD not in repr(summary)
    assert PASSWORD not in repr(harness.reporter.progress)


def test_a_completed_run_is_not_marked_as_cancelled(tmp_path: Path) -> None:
    cancel = Event()
    harness = Harness(tmp_path, [_K1], cancel=cancel)

    harness.run()

    assert not cancel.is_set()


@pytest.mark.tc("US-015/TC-010")
def test_a_listing_job_downloads_its_keys_without_opening_the_portal(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [])

    summary = harness.run(listing_job([_K1, _K2, _K3], [invalid_key()]))

    assert harness.log.events == ["authorize", "authorize", "authorize"]
    assert harness.session.credentials == []
    assert (summary.totals.listed, summary.totals.downloaded, summary.totals.invalid) == (4, 3, 1)


def test_a_listing_job_applies_its_download_mode(tmp_path: Path) -> None:
    first = Harness(tmp_path, [_K1, _K2], responses={_K2: NOT_AUTHORIZED})
    first.run()
    second = Harness(tmp_path, [], key_states=first.key_states)
    job = replace(listing_job([_K1, _K2, _K3]), download_mode=DownloadMode.FAILED_ONLY)

    second.run(job)

    assert second.authorization.calls == [_K2]


def test_a_listing_job_saves_the_state_of_its_invalid_keys(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [])

    harness.run(listing_job([_K1], [invalid_key()]))

    assert harness.key_states.states_for(_RUC)["12345"] is KeyFinalStatus.INVALID
