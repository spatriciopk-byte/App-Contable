"""Pruebas unitarias de la lectura del listado: duplicadas, inválidas, vacíos y mes de emisión."""

from datetime import date
from pathlib import Path

import pytest

from sri_descargas.domain.access_key import voucher_type_code
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.voucher_listing import ListingFormatError, merge_listings, parse_listing
from tests.unit.access_key_support import make_access_key
from tests.unit.listing_support import COLUMNS, build_listing, build_row

_OCTOBER = make_access_key(date(2026, 10, 15), sequence=1)
_OCTOBER_2 = make_access_key(date(2026, 10, 20), sequence=2)
_SEPTEMBER = make_access_key(date(2026, 9, 30), sequence=3)
_FIXTURE = (
    Path(__file__).resolve().parents[1]
    / "integration"
    / "fixtures"
    / "listados"
    / "facturas_ficticias_2026-10.txt"
)


def test_the_voucher_type_is_read_from_digits_nine_and_ten() -> None:
    assert voucher_type_code(make_access_key(date(2026, 10, 1), voucher_type="04")) == "04"


def test_valid_keys_are_extracted_with_their_type_and_issue_month() -> None:
    listing = parse_listing(build_listing([build_row(_OCTOBER), build_row(_OCTOBER_2)]))

    assert [key.access_key for key in listing.valid_keys] == [_OCTOBER, _OCTOBER_2]
    assert {key.voucher_type for key in listing.valid_keys} == {"01"}
    assert {key.issue_month for key in listing.valid_keys} == {"2026-10"}
    assert listing.invalid_keys == ()


def test_the_same_key_is_registered_only_once() -> None:
    listing = parse_listing(build_listing([build_row(_OCTOBER), build_row(_OCTOBER)]))

    assert [key.access_key for key in listing.valid_keys] == [_OCTOBER]
    assert listing.duplicates == 1
    assert listing.row_count == 2


def test_a_key_with_a_wrong_check_digit_is_marked_invalid() -> None:
    wrong = _OCTOBER[:-1] + ("0" if _OCTOBER[-1] != "0" else "1")

    listing = parse_listing(build_listing([build_row(wrong)]))

    assert listing.valid_keys == ()
    assert len(listing.invalid_keys) == 1
    invalid = listing.invalid_keys[0]
    assert invalid.access_key == wrong
    assert invalid.status is KeyFinalStatus.INVALID
    assert invalid.reason is not None
    assert "inválida" in invalid.reason.lower()
    assert (invalid.attempts, invalid.sri_message, invalid.issue_date) == (0, None, None)


def test_a_key_with_the_wrong_length_is_marked_invalid() -> None:
    listing = parse_listing(build_listing([build_row("12345")]))

    assert [key.access_key for key in listing.invalid_keys] == ["12345"]
    assert listing.invalid_keys[0].voucher_type is None


def test_a_repeated_invalid_key_is_registered_once() -> None:
    listing = parse_listing(build_listing([build_row("12345"), build_row("12345")]))

    assert len(listing.invalid_keys) == 1
    assert listing.duplicates == 1


def test_rows_without_a_key_are_discarded() -> None:
    listing = parse_listing(build_listing([build_row(""), build_row(_OCTOBER), "", "   "]))

    assert [key.access_key for key in listing.valid_keys] == [_OCTOBER]
    assert listing.row_count == 1


def test_each_key_keeps_its_own_issue_month_whatever_the_listing_it_came_in() -> None:
    listing = parse_listing(build_listing([build_row(_OCTOBER), build_row(_SEPTEMBER)]))

    months = {key.access_key: key.issue_month for key in listing.valid_keys}
    assert months == {_OCTOBER: "2026-10", _SEPTEMBER: "2026-09"}


def test_an_empty_file_means_zero_vouchers_and_is_not_an_error() -> None:
    listing = parse_listing(b"")

    assert (listing.valid_keys, listing.invalid_keys, listing.row_count) == ((), (), 0)


def test_a_file_with_only_the_header_means_zero_vouchers() -> None:
    listing = parse_listing(build_listing([]))

    assert listing.valid_keys == ()
    assert listing.row_count == 0


def test_windows_line_endings_are_supported() -> None:
    listing = parse_listing(build_listing([build_row(_OCTOBER)], eol="\r\n"))

    assert [key.access_key for key in listing.valid_keys] == [_OCTOBER]


def test_latin_1_text_is_read_without_errors() -> None:
    row = build_row(_OCTOBER, issuer_name="ÓPTICA NIÑO Y CÍA.")

    listing = parse_listing(build_listing([row]))

    assert len(listing.valid_keys) == 1


@pytest.mark.parametrize("missing", COLUMNS)
def test_a_header_without_any_of_the_twelve_columns_is_rejected(missing: str) -> None:
    columns = [column for column in COLUMNS if column != missing]

    with pytest.raises(ListingFormatError, match=missing):
        parse_listing(build_listing([], columns=columns))


def test_extra_columns_are_tolerated() -> None:
    columns = (*COLUMNS, "COLUMNA_NUEVA")
    row = build_row(_OCTOBER) + "\tvalor"

    listing = parse_listing(build_listing([row], columns=columns))

    assert [key.access_key for key in listing.valid_keys] == [_OCTOBER]


def test_the_anonymized_fixture_is_read_end_to_end() -> None:
    listing = parse_listing(_FIXTURE.read_bytes())

    assert len(listing.valid_keys) == 3
    assert len(listing.invalid_keys) == 2
    assert listing.duplicates == 1
    assert {key.issue_month for key in listing.valid_keys} == {"2026-09", "2026-10"}


def test_merging_listings_keeps_one_header_and_all_the_rows() -> None:
    first = build_listing([build_row(_OCTOBER)])
    second = build_listing([build_row(_OCTOBER_2)])

    merged = merge_listings([first, b"", second])

    assert merged == build_listing([build_row(_OCTOBER), build_row(_OCTOBER_2)])


def test_merging_a_single_listing_returns_it_untouched() -> None:
    only = build_listing([build_row(_OCTOBER)], eol="\r\n")

    assert merge_listings([b"", only]) == only


def test_merging_only_empty_listings_gives_an_empty_listing() -> None:
    assert merge_listings([b"", b""]) == b""


def test_merging_listings_with_different_headers_is_a_format_error() -> None:
    other = build_listing([build_row(_OCTOBER)], columns=(*COLUMNS[:-1], "OTRA"))

    with pytest.raises(ListingFormatError):
        merge_listings([build_listing([build_row(_OCTOBER)]), other])
