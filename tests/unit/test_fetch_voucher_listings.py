"""Pruebas unitarias de FetchVoucherListings: recorrido, listado original, vacíos y rango."""

from datetime import date
from pathlib import Path
from threading import Event

import pytest

from sri_descargas.application.use_cases.fetch_voucher_listings import FetchVoucherListings
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.voucher_type_errors import VoucherTypeNotEnabledError
from tests.unit.access_key_support import make_access_key
from tests.unit.job_fakes import FixedClock
from tests.unit.listing_support import build_listing, build_row

_RUC = "1790012345001"
_TODAY = date(2026, 11, 17)
_SEPT = make_access_key(date(2026, 9, 12), sequence=1)
_OCT = make_access_key(date(2026, 10, 12), sequence=2)
_OCT_B = make_access_key(date(2026, 10, 25), sequence=3)
_NOV = make_access_key(date(2026, 11, 3), sequence=4)
_CREDIT_NOTE = make_access_key(date(2026, 10, 30), voucher_type="04", sequence=5)
_INVOICE = VoucherType.INVOICE
_Call = tuple[VoucherType, int, int, int | None]


class FakeFetcher:
    """Puerto de prueba: entrega listados guardados por (tipo, año, mes) y anota cada pedido."""

    def __init__(
        self,
        listings: dict[tuple[VoucherType, int, int], bytes] | None = None,
        enabled: frozenset[VoucherType] = frozenset({VoucherType.INVOICE}),
        cancel_after: tuple[Event, int] | None = None,
    ) -> None:
        """Recibe los listados, los tipos habilitados y, si se pide, cuándo cancelar."""
        self.listings = listings or {}
        self.enabled = enabled
        self.calls: list[_Call] = []
        self._cancel_after = cancel_after

    def ensure_enabled(self, voucher_type: VoucherType) -> None:
        if voucher_type not in self.enabled:
            raise VoucherTypeNotEnabledError(voucher_type)

    def fetch(self, voucher_type: VoucherType, year: int, month: int, day: int | None) -> bytes:
        self.calls.append((voucher_type, year, month, day))
        if self._cancel_after and len(self.calls) == self._cancel_after[1]:
            self._cancel_after[0].set()
        return self.listings.get((voucher_type, year, month), b"")


class FakeStore:
    """Almacén de prueba: guarda en memoria lo que recibe."""

    def __init__(self) -> None:
        """Empieza vacío."""
        self.saved: list[tuple[str, str, VoucherType, bytes]] = []

    def save(
        self, identification: str, month: str, voucher_type: VoucherType, content: bytes
    ) -> Path:
        self.saved.append((identification, month, voucher_type, content))
        return Path(f"{identification}/{month}/listados/{voucher_type.value}.txt")


def _run(
    fetcher: FakeFetcher,
    store: FakeStore,
    date_from: date,
    date_to: date,
    voucher_types: tuple[VoucherType, ...] = (_INVOICE,),
    cancel: Event | None = None,
    today: date = _TODAY,
):  # noqa: ANN202
    use_case = FetchVoucherListings(fetcher, store, FixedClock(today=today))
    return use_case.execute(_RUC, voucher_types, date_from, date_to, cancel)


def test_the_period_is_walked_month_by_month_asking_for_the_whole_month() -> None:
    fetcher = FakeFetcher()

    _run(fetcher, FakeStore(), date(2026, 9, 1), date(2026, 11, 17))

    assert fetcher.calls == [
        (_INVOICE, 2026, 9, None),
        (_INVOICE, 2026, 10, None),
        (_INVOICE, 2026, 11, None),
    ]


def test_a_partial_range_inside_one_month_is_asked_day_by_day() -> None:
    fetcher = FakeFetcher()

    _run(fetcher, FakeStore(), date(2026, 10, 1), date(2026, 10, 14))

    assert fetcher.calls == [(_INVOICE, 2026, 10, day) for day in range(1, 15)]


def test_a_range_not_starting_on_day_one_is_asked_from_its_first_day() -> None:
    fetcher = FakeFetcher()

    _run(fetcher, FakeStore(), date(2026, 10, 5), date(2026, 10, 14))

    assert [call[3] for call in fetcher.calls] == list(range(5, 15))


def test_a_range_ending_today_asks_for_the_whole_month_even_if_the_month_is_not_over() -> None:
    fetcher = FakeFetcher()

    _run(fetcher, FakeStore(), date(2026, 11, 1), date(2026, 11, 17))

    assert fetcher.calls == [(_INVOICE, 2026, 11, None)]


def test_a_range_ending_the_day_before_today_is_asked_day_by_day() -> None:
    fetcher = FakeFetcher()

    _run(fetcher, FakeStore(), date(2026, 11, 1), date(2026, 11, 16))

    assert [call[3] for call in fetcher.calls] == list(range(1, 17))


def test_a_multi_month_period_asks_whole_for_middle_months_and_days_at_the_edges() -> None:
    fetcher = FakeFetcher()

    _run(fetcher, FakeStore(), date(2026, 8, 30), date(2026, 11, 3))

    assert [call[2:] for call in fetcher.calls] == [
        (8, 30),
        (8, 31),
        (9, None),
        (10, None),
        (11, 1),
        (11, 2),
        (11, 3),
    ]


def test_the_daily_responses_of_a_month_are_stored_as_a_single_listing() -> None:
    class PerDay(FakeFetcher):
        def fetch(self, voucher_type: VoucherType, year: int, month: int, day: int | None) -> bytes:
            self.calls.append((voucher_type, year, month, day))
            return {
                1: build_listing([build_row(_OCT)]),
                2: b"",
                3: build_listing([build_row(_OCT_B)]),
            }[day or 0]

    store = FakeStore()

    result = _run(PerDay(), store, date(2026, 10, 1), date(2026, 10, 3))

    assert store.saved == [
        (_RUC, "2026-10", _INVOICE, build_listing([build_row(_OCT), build_row(_OCT_B)]))
    ]
    assert [key.access_key for key in result.valid_keys] == [_OCT, _OCT_B]
    assert result.outcomes[0].row_count == 2


def test_a_partial_month_with_every_day_empty_is_zero_and_stores_nothing() -> None:
    store = FakeStore()

    result = _run(FakeFetcher(), store, date(2026, 10, 1), date(2026, 10, 3))

    assert store.saved == []
    assert [(o.month, o.row_count, o.stored_at) for o in result.outcomes] == [("2026-10", 0, None)]


def test_a_cancellation_between_daily_queries_keeps_what_was_listed() -> None:
    cancel = Event()
    fetcher = FakeFetcher(cancel_after=(cancel, 2))
    store = FakeStore()

    _run(fetcher, store, date(2026, 10, 1), date(2026, 10, 10), cancel=cancel)

    assert len(fetcher.calls) == 2


def test_months_after_today_are_never_requested() -> None:
    fetcher = FakeFetcher()

    _run(fetcher, FakeStore(), date(2026, 10, 1), date(2026, 12, 31))

    assert [(call[1], call[2]) for call in fetcher.calls] == [(2026, 10), (2026, 11)]


def test_the_first_day_of_the_current_month_has_nothing_before_today_and_is_skipped() -> None:
    fetcher = FakeFetcher()

    _run(fetcher, FakeStore(), date(2026, 10, 20), date(2026, 11, 1), today=date(2026, 11, 1))

    assert {(call[1], call[2]) for call in fetcher.calls} == {(2026, 10)}


def test_every_enabled_type_is_listed_for_every_month() -> None:
    fetcher = FakeFetcher(enabled=frozenset({_INVOICE, VoucherType.CREDIT_NOTE}))

    _run(
        fetcher,
        FakeStore(),
        date(2026, 10, 1),
        date(2026, 11, 17),
        voucher_types=(_INVOICE, VoucherType.CREDIT_NOTE),
    )

    assert [(call[0], call[2]) for call in fetcher.calls] == [
        (_INVOICE, 10),
        (_INVOICE, 11),
        (VoucherType.CREDIT_NOTE, 10),
        (VoucherType.CREDIT_NOTE, 11),
    ]


def test_each_listing_is_kept_exactly_as_it_arrived_in_its_month() -> None:
    october = build_listing([build_row(_OCT)])
    fetcher = FakeFetcher({(_INVOICE, 2026, 10): october})
    store = FakeStore()

    result = _run(fetcher, store, date(2026, 10, 1), date(2026, 10, 31))

    assert store.saved == [(_RUC, "2026-10", _INVOICE, october)]
    assert result.outcomes[0].stored_at == Path(f"{_RUC}/2026-10/listados/01.txt")


def test_a_month_without_vouchers_is_recorded_as_zero_and_is_not_an_error() -> None:
    store = FakeStore()

    result = _run(FakeFetcher(), store, date(2026, 10, 1), date(2026, 10, 31))

    assert store.saved == []
    assert [(o.month, o.row_count, o.stored_at) for o in result.outcomes] == [("2026-10", 0, None)]
    assert result.valid_keys == ()


def test_a_listing_with_only_the_header_is_zero_vouchers_but_is_kept() -> None:
    header_only = build_listing([])
    store = FakeStore()

    result = _run(
        FakeFetcher({(_INVOICE, 2026, 10): header_only}),
        store,
        date(2026, 10, 1),
        date(2026, 10, 31),
    )

    assert result.outcomes[0].row_count == 0
    assert len(store.saved) == 1


def test_keys_come_back_with_their_issue_month_whatever_the_listing_they_came_in() -> None:
    listing = build_listing([build_row(_OCT), build_row(_SEPT)])

    result = _run(
        FakeFetcher({(_INVOICE, 2026, 10): listing}),
        FakeStore(),
        date(2026, 10, 1),
        date(2026, 10, 31),
    )

    assert {key.access_key: key.issue_month for key in result.valid_keys} == {
        _OCT: "2026-10",
        _SEPT: "2026-09",
    }


def test_a_key_issued_outside_the_requested_range_is_kept_and_reported_as_out_of_range() -> None:
    listing = build_listing([build_row(_OCT), build_row(_SEPT), build_row(_OCT_B)])

    result = _run(
        FakeFetcher({(_INVOICE, 2026, 10): listing}),
        FakeStore(),
        date(2026, 10, 1),
        date(2026, 10, 20),
    )

    assert [key.access_key for key in result.valid_keys] == [_OCT, _SEPT, _OCT_B]
    assert result.out_of_range == (_SEPT, _OCT_B)


def test_the_same_key_in_two_monthly_listings_is_registered_once() -> None:
    fetcher = FakeFetcher(
        {
            (_INVOICE, 2026, 10): build_listing([build_row(_OCT), build_row(_NOV)]),
            (_INVOICE, 2026, 11): build_listing([build_row(_NOV)]),
        }
    )

    result = _run(fetcher, FakeStore(), date(2026, 10, 1), date(2026, 11, 17))

    assert [key.access_key for key in result.valid_keys] == [_OCT, _NOV]
    assert result.duplicates == 1


def test_invalid_keys_are_returned_with_their_status() -> None:
    listing = build_listing([build_row("12345"), build_row(_OCT)])

    result = _run(
        FakeFetcher({(_INVOICE, 2026, 10): listing}),
        FakeStore(),
        date(2026, 10, 1),
        date(2026, 10, 31),
    )

    assert [(key.access_key, key.status) for key in result.invalid_keys] == [
        ("12345", KeyFinalStatus.INVALID)
    ]
    assert [key.access_key for key in result.valid_keys] == [_OCT]


def test_a_type_that_is_not_enabled_is_rejected_before_opening_the_portal() -> None:
    fetcher = FakeFetcher()

    with pytest.raises(VoucherTypeNotEnabledError):
        _run(
            fetcher,
            FakeStore(),
            date(2026, 10, 1),
            date(2026, 10, 31),
            voucher_types=(_INVOICE, VoucherType.CREDIT_NOTE),
        )

    assert fetcher.calls == []


def test_a_cancellation_stops_the_walk_and_keeps_what_was_listed() -> None:
    cancel = Event()
    fetcher = FakeFetcher(
        {(_INVOICE, 2026, 9): build_listing([build_row(_SEPT)])}, cancel_after=(cancel, 1)
    )

    result = _run(fetcher, FakeStore(), date(2026, 9, 1), date(2026, 11, 5), cancel=cancel)

    assert len(fetcher.calls) == 1
    assert [key.access_key for key in result.valid_keys] == [_SEPT]


def test_a_portal_failure_is_not_swallowed() -> None:
    class Failing(FakeFetcher):
        def fetch(self, voucher_type: VoucherType, year: int, month: int, day: int | None) -> bytes:
            raise JobFailedError(ErrorCode.CAPTCHA_TIMEOUT, "captcha vencido")

    with pytest.raises(JobFailedError):
        _run(Failing(), FakeStore(), date(2026, 10, 1), date(2026, 10, 31))
