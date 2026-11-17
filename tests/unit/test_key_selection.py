"""Pruebas unitarias de la selección de claves por modo de descarga y de la reanudación."""

import pytest

from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.key_selection import SELECTION_RULES, select_keys

_NEW, _DOWNLOADED, _NOT_AUTHORIZED, _MISSING, _INVALID = (
    "k-new",
    "k-ok",
    "k-na",
    "k-miss",
    "k-bad",
)
_KEYS = (_NEW, _DOWNLOADED, _NOT_AUTHORIZED, _MISSING, _INVALID)
_STATES = {
    _DOWNLOADED: KeyFinalStatus.DOWNLOADED,
    _NOT_AUTHORIZED: KeyFinalStatus.NOT_AUTHORIZED,
    _MISSING: KeyFinalStatus.MISSING,
    _INVALID: KeyFinalStatus.INVALID,
}


def test_pending_queries_new_keys_and_missing_ones() -> None:
    assert select_keys(_KEYS, _STATES, DownloadMode.PENDING) == (_NEW, _MISSING)


def test_failed_only_queries_missing_and_not_authorized_keys() -> None:
    assert select_keys(_KEYS, _STATES, DownloadMode.FAILED_ONLY) == (_NOT_AUTHORIZED, _MISSING)


def test_all_queries_every_valid_key() -> None:
    assert select_keys(_KEYS, _STATES, DownloadMode.ALL) == (
        _NEW,
        _DOWNLOADED,
        _NOT_AUTHORIZED,
        _MISSING,
    )


@pytest.mark.parametrize("mode", list(DownloadMode))
def test_an_invalid_key_is_never_queried_in_any_mode(mode: DownloadMode) -> None:
    assert _INVALID not in select_keys(_KEYS, _STATES, mode)


@pytest.mark.parametrize("mode", list(DownloadMode))
def test_the_order_of_the_keys_is_kept(mode: DownloadMode) -> None:
    selected = select_keys(_KEYS, _STATES, mode)

    assert list(selected) == [key for key in _KEYS if key in selected]


@pytest.mark.parametrize("mode", list(DownloadMode))
def test_a_repeated_key_is_selected_only_once(mode: DownloadMode) -> None:
    selected = select_keys([*_KEYS, *_KEYS, _MISSING], _STATES, mode)

    assert len(selected) == len(set(selected))


def test_resuming_with_a_wider_range_only_takes_what_is_pending() -> None:
    first_run = ("a", "b", "c")
    states = {key: KeyFinalStatus.DOWNLOADED for key in first_run}

    selected = select_keys(("a", "b", "c", "d", "e"), states, DownloadMode.PENDING)

    assert selected == ("d", "e")


def test_resuming_the_same_range_with_everything_downloaded_queries_nothing() -> None:
    states = {key: KeyFinalStatus.DOWNLOADED for key in ("a", "b")}

    assert select_keys(("a", "b"), states, DownloadMode.PENDING) == ()
    assert select_keys(("a", "b"), states, DownloadMode.FAILED_ONLY) == ()


def test_there_are_no_keys_to_select_from_nothing() -> None:
    assert select_keys((), {}, DownloadMode.PENDING) == ()


def test_every_mode_has_its_rule_in_the_table() -> None:
    assert set(SELECTION_RULES) == set(DownloadMode)


def test_no_rule_ever_selects_invalid_keys() -> None:
    assert all(KeyFinalStatus.INVALID not in eligible for eligible in SELECTION_RULES.values())
