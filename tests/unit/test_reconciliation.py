"""Pruebas unitarias de la conciliación: cuadre de totales, claves inválidas y fuera de rango."""

from datetime import date

import pytest

from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_models import NotDownloadedKey, OutputFolder, SriMessage
from sri_descargas.domain.reconciliation import ReconciliationError, reconcile
from tests.unit.access_key_support import make_access_key

_FROM, _TO = date(2026, 10, 1), date(2026, 10, 31)
_OK1 = make_access_key(date(2026, 10, 5), sequence=1)
_OK2 = make_access_key(date(2026, 10, 6), sequence=2)
_NA = make_access_key(date(2026, 10, 7), sequence=3)
_MISS = make_access_key(date(2026, 10, 8), sequence=4)
_OUT = make_access_key(date(2026, 9, 30), sequence=5)
_MESSAGE = SriMessage("39", "FIRMA INVALIDA", "detalle")


def _entry(key: str, status: KeyFinalStatus, reason: str | None = None) -> NotDownloadedKey:
    return NotDownloadedKey(
        access_key=key,
        voucher_type="01" if len(key) == 49 else None,
        issue_date=date(2026, 10, 7) if len(key) == 49 else None,
        status=status,
        reason=reason,
        sri_message=_MESSAGE if status is KeyFinalStatus.NOT_AUTHORIZED else None,
        attempts=1,
    )


_NOT_AUTHORIZED = _entry(_NA, KeyFinalStatus.NOT_AUTHORIZED, "NO AUTORIZADO")
_MISSING = _entry(_MISS, KeyFinalStatus.MISSING, "RETRIES_EXHAUSTED")
_INVALID = _entry("12345", KeyFinalStatus.INVALID)


def _summary(**overrides: object):  # noqa: ANN202
    arguments: dict[str, object] = {
        "valid_keys": [_OK1, _OK2, _NA, _MISS],
        "invalid_keys": [_INVALID],
        "downloaded": {_OK1, _OK2},
        "not_downloaded": [_NOT_AUTHORIZED, _MISSING],
        "date_from": _FROM,
        "date_to": _TO,
    }
    arguments.update(overrides)
    return reconcile(**arguments)  # type: ignore[arg-type]


def test_the_totals_count_each_final_state() -> None:
    totals = _summary().totals

    assert (totals.listed, totals.invalid, totals.valid) == (5, 1, 4)
    assert (totals.downloaded, totals.not_authorized, totals.missing) == (2, 1, 1)


def test_downloaded_plus_not_authorized_plus_missing_equal_the_valid_keys() -> None:
    totals = _summary().totals

    assert totals.downloaded + totals.not_authorized + totals.missing == totals.valid
    assert totals.listed == totals.valid + totals.invalid


def test_the_not_downloaded_list_keeps_each_reason_and_sri_message() -> None:
    summary = _summary()

    assert summary.not_downloaded == (_NOT_AUTHORIZED, _MISSING, _INVALID)
    assert summary.not_downloaded[0].sri_message == _MESSAGE
    assert summary.not_downloaded[1].reason == "RETRIES_EXHAUSTED"


def test_downloaded_keys_never_appear_in_the_not_downloaded_list() -> None:
    summary = _summary()

    assert _OK1 not in [entry.access_key for entry in summary.not_downloaded]


def test_keys_issued_outside_the_requested_range_are_counted_and_also_in_their_state() -> None:
    summary = _summary(
        valid_keys=[_OK1, _OK2, _NA, _MISS, _OUT],
        downloaded={_OK1, _OK2, _OUT},
    )

    totals = summary.totals
    assert totals.outside_requested_period == 1
    assert totals.downloaded == 3
    assert totals.downloaded + totals.not_authorized + totals.missing == totals.valid


def test_a_range_that_covers_every_key_has_none_outside() -> None:
    assert _summary().totals.outside_requested_period == 0


def test_the_range_limits_are_inclusive() -> None:
    first = make_access_key(date(2026, 10, 1), sequence=8)
    last = make_access_key(date(2026, 10, 31), sequence=9)

    summary = _summary(
        valid_keys=[first, last], invalid_keys=[], downloaded={first, last}, not_downloaded=[]
    )

    assert summary.totals.outside_requested_period == 0


def test_a_repeated_valid_key_is_counted_once() -> None:
    summary = _summary(valid_keys=[_OK1, _OK1, _OK2, _NA, _MISS])

    assert summary.totals.valid == 4


def test_a_repeated_invalid_key_is_counted_once() -> None:
    summary = _summary(invalid_keys=[_INVALID, _INVALID])

    assert (summary.totals.invalid, summary.totals.listed) == (1, 5)


def test_a_completed_job_with_an_unresolved_key_is_a_reconciliation_error() -> None:
    with pytest.raises(ReconciliationError, match="no cuadran"):
        _summary(downloaded={_OK1})


def test_an_incomplete_job_does_not_count_the_keys_it_did_not_reach() -> None:
    summary = _summary(downloaded={_OK1}, not_downloaded=[], complete=False)

    totals = summary.totals
    assert (totals.downloaded, totals.not_authorized, totals.missing) == (1, 0, 0)
    assert totals.valid == 4
    assert summary.not_downloaded == (_INVALID,)


def test_a_key_that_is_both_downloaded_and_not_downloaded_is_an_error() -> None:
    with pytest.raises(ReconciliationError, match="contradic"):
        _summary(downloaded={_OK1, _OK2, _NA, _MISS})


def test_a_not_downloaded_key_that_is_not_in_the_listing_is_ignored() -> None:
    stranger = _entry(make_access_key(date(2026, 10, 9), sequence=77), KeyFinalStatus.MISSING)

    summary = _summary(not_downloaded=[_NOT_AUTHORIZED, _MISSING, stranger])

    assert stranger not in summary.not_downloaded
    assert summary.totals.missing == 1


def test_an_empty_job_has_all_totals_in_zero() -> None:
    summary = reconcile([], [], set(), [], _FROM, _TO)

    assert summary.totals.listed == summary.totals.valid == summary.totals.downloaded == 0
    assert summary.not_downloaded == ()


def test_the_output_folders_are_passed_through() -> None:
    folder = OutputFolder(month="2026-10", directory="C:\\salida\\2026-10", excel_file=None)

    assert _summary(outputs=[folder]).outputs == (folder,)


def test_the_summary_without_outputs_has_an_empty_list() -> None:
    assert _summary().outputs == ()


def test_two_entries_for_the_same_key_count_once() -> None:
    summary = _summary(not_downloaded=[_NOT_AUTHORIZED, _NOT_AUTHORIZED, _MISSING])

    assert (summary.totals.not_authorized, summary.totals.missing) == (1, 1)
