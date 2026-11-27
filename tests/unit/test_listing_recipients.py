"""Pruebas unitarias de la lectura de los receptores (IDENTIFICACION_RECEPTOR) de un listado."""

import pytest

from sri_descargas.domain.voucher_listing import ListingFormatError, listing_recipients
from tests.unit.listing_support import COLUMNS, build_listing, build_row
from tests.unit.real_runner_support import march_key
from tests.unit.test_download_job import make_job

_RUC = make_job().identification
_K1, _K2 = march_key(5, 1), march_key(6, 2)


def test_it_returns_each_recipient_once_in_order_of_appearance() -> None:
    content = build_listing(
        [
            build_row(_K1, recipient="1710034065"),
            build_row(_K2, recipient="0102030405"),
            build_row(_K1, recipient="1710034065"),
        ]
    )

    assert listing_recipients(content) == ("1710034065", "0102030405")


def test_a_row_with_a_key_and_no_recipient_is_reported_as_an_empty_recipient() -> None:
    content = build_listing([build_row(_K1, recipient=_RUC), build_row(_K2, recipient="")])

    assert listing_recipients(content) == (_RUC, "")


def test_rows_without_a_key_are_ignored() -> None:
    content = build_listing([build_row("", recipient="9999999999"), build_row(_K1, recipient=_RUC)])

    assert listing_recipients(content) == (_RUC,)


def test_an_empty_listing_has_no_recipients() -> None:
    assert listing_recipients(b"") == ()


def test_it_rejects_a_header_without_the_expected_columns() -> None:
    columns = [column for column in COLUMNS if column != "IDENTIFICACION_RECEPTOR"]
    content = build_listing([build_row(_K1)], columns=columns)

    with pytest.raises(ListingFormatError, match="IDENTIFICACION_RECEPTOR"):
        listing_recipients(content)
