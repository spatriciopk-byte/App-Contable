"""Pruebas unitarias del estado de claves: por cliente, sin duplicar y con el reintento."""

import threading
from datetime import date

from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_models import NotDownloadedKey
from sri_descargas.infrastructure.memory.in_memory_key_state_repository import (
    InMemoryKeyStateRepository,
)
from tests.unit.access_key_support import make_access_key

_RUC = "1790012345001"
_OTHER_RUC = "1710034065"
_KEY = make_access_key(date(2026, 10, 20), sequence=1)
_OTHER_KEY = make_access_key(date(2026, 10, 21), sequence=2)


def _not_downloaded(number: int, status: KeyFinalStatus) -> NotDownloadedKey:
    return NotDownloadedKey(
        access_key=make_access_key(date(2026, 10, 1), sequence=number),
        voucher_type="01",
        issue_date=date(2026, 10, 1),
        status=status,
        reason=None,
        sri_message=None,
        attempts=1,
    )


def test_downloaded_is_a_final_state_next_to_the_existing_ones() -> None:
    assert KeyFinalStatus.DOWNLOADED.value == "DOWNLOADED"
    assert {s.value for s in KeyFinalStatus} == {
        "DOWNLOADED",
        "NOT_AUTHORIZED",
        "MISSING",
        "INVALID",
    }


def test_a_key_that_was_never_recorded_has_no_state() -> None:
    assert InMemoryKeyStateRepository().state_of(_RUC, _KEY) is None


def test_the_state_of_a_key_is_recorded_per_client() -> None:
    repository = InMemoryKeyStateRepository()

    repository.record_state(_RUC, _KEY, KeyFinalStatus.DOWNLOADED)

    assert repository.state_of(_RUC, _KEY) is KeyFinalStatus.DOWNLOADED
    assert repository.state_of(_OTHER_RUC, _KEY) is None


def test_recording_the_same_key_again_replaces_its_state_without_duplicating_it() -> None:
    repository = InMemoryKeyStateRepository()

    repository.record_state(_RUC, _KEY, KeyFinalStatus.MISSING)
    repository.record_state(_RUC, _KEY, KeyFinalStatus.DOWNLOADED)

    assert repository.states_for(_RUC) == {_KEY: KeyFinalStatus.DOWNLOADED}


def test_the_states_of_a_client_include_every_key_it_has() -> None:
    repository = InMemoryKeyStateRepository()
    repository.record_state(_RUC, _KEY, KeyFinalStatus.DOWNLOADED)
    repository.record_state(_RUC, _OTHER_KEY, KeyFinalStatus.NOT_AUTHORIZED)
    repository.record_state(_OTHER_RUC, _KEY, KeyFinalStatus.MISSING)

    assert repository.states_for(_RUC) == {
        _KEY: KeyFinalStatus.DOWNLOADED,
        _OTHER_KEY: KeyFinalStatus.NOT_AUTHORIZED,
    }


def test_a_client_without_keys_has_an_empty_state() -> None:
    assert InMemoryKeyStateRepository().states_for(_RUC) == {}


def test_the_returned_states_are_a_copy() -> None:
    repository = InMemoryKeyStateRepository()
    repository.record_state(_RUC, _KEY, KeyFinalStatus.DOWNLOADED)

    snapshot = repository.states_for(_RUC)
    snapshot[_OTHER_KEY] = KeyFinalStatus.MISSING  # type: ignore[index]

    assert _OTHER_KEY not in repository.states_for(_RUC)


def test_recording_from_several_threads_loses_no_key() -> None:
    repository = InMemoryKeyStateRepository()
    keys = [make_access_key(date(2026, 10, 1), sequence=n) for n in range(1, 41)]

    threads = [
        threading.Thread(
            target=repository.record_state, args=(_RUC, key, KeyFinalStatus.DOWNLOADED)
        )
        for key in keys
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=5)

    assert set(repository.states_for(_RUC)) == set(keys)


def test_the_job_level_record_used_by_the_retry_still_returns_only_missing_keys() -> None:
    repository = InMemoryKeyStateRepository()
    missing = _not_downloaded(1, KeyFinalStatus.MISSING)
    not_authorized = _not_downloaded(2, KeyFinalStatus.NOT_AUTHORIZED)

    repository.record("job-1", (missing, not_authorized))

    assert repository.missing_keys("job-1") == (missing,)
    assert repository.missing_keys("otro") == ()


def test_the_detail_of_a_not_downloaded_key_is_kept_per_client() -> None:
    repository = InMemoryKeyStateRepository()
    detail = _not_downloaded(1, KeyFinalStatus.NOT_AUTHORIZED)

    repository.record_detail(_RUC, detail)

    assert repository.details_for(_RUC) == {detail.access_key: detail}
    assert repository.details_for(_OTHER_RUC) == {}


def test_a_newer_detail_replaces_the_older_one_of_the_same_key() -> None:
    repository = InMemoryKeyStateRepository()
    first = _not_downloaded(1, KeyFinalStatus.MISSING)
    second = _not_downloaded(1, KeyFinalStatus.NOT_AUTHORIZED)

    repository.record_detail(_RUC, first)
    repository.record_detail(_RUC, second)

    assert repository.details_for(_RUC) == {first.access_key: second}


def test_downloading_a_key_removes_its_detail() -> None:
    repository = InMemoryKeyStateRepository()
    detail = _not_downloaded(1, KeyFinalStatus.MISSING)
    repository.record_detail(_RUC, detail)

    repository.record_state(_RUC, detail.access_key, KeyFinalStatus.DOWNLOADED)

    assert repository.details_for(_RUC) == {}


def test_the_returned_details_are_a_copy() -> None:
    repository = InMemoryKeyStateRepository()
    repository.record_detail(_RUC, _not_downloaded(1, KeyFinalStatus.MISSING))

    snapshot = repository.details_for(_RUC)
    snapshot.clear()  # type: ignore[attr-defined]

    assert len(repository.details_for(_RUC)) == 1
