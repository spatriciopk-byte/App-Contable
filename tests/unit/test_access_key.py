"""Pruebas unitarias de la clave de acceso: validación módulo 11 y mes de emisión."""

from datetime import date

import pytest

from sri_descargas.domain.access_key import is_valid_access_key, issue_date, issue_month
from tests.unit.access_key_support import make_access_key

# Calculada aparte, dígito por dígito, con la regla del SRI (pesos 2 a 7 de derecha a izquierda)
_VALID_KEY = "1503202601179001234560011001001000000123123456785"


def test_a_key_with_48_digits_and_a_correct_check_digit_is_valid() -> None:
    assert is_valid_access_key(_VALID_KEY)


def test_generated_keys_are_valid() -> None:
    assert is_valid_access_key(make_access_key(date(2026, 10, 15), sequence=7))


@pytest.mark.parametrize("wrong_digit", ["0", "1", "2", "3", "4", "6", "7", "8", "9"])
def test_a_wrong_check_digit_is_invalid(wrong_digit: str) -> None:
    assert not is_valid_access_key(_VALID_KEY[:-1] + wrong_digit)


def test_changing_any_other_digit_is_detected() -> None:
    changed = _VALID_KEY[:20] + ("0" if _VALID_KEY[20] != "0" else "1") + _VALID_KEY[21:]

    assert not is_valid_access_key(changed)


@pytest.mark.parametrize("length", [0, 10, 48, 50])
def test_a_key_with_the_wrong_length_is_invalid(length: int) -> None:
    assert not is_valid_access_key(_VALID_KEY[:1] * length)


@pytest.mark.parametrize("value", ["a" * 49, _VALID_KEY[:48] + "x", " " + _VALID_KEY[1:], "١" * 49])
def test_a_key_with_non_ascii_digits_is_invalid(value: str) -> None:
    assert not is_valid_access_key(value)


def test_a_remainder_that_gives_eleven_or_ten_uses_zero_or_one() -> None:
    results = {make_access_key(date(2026, 1, 1), sequence=n)[-1] for n in range(1, 60)}

    assert {"0", "1"} <= results


def test_the_issue_month_comes_from_digits_one_to_eight() -> None:
    assert issue_month(_VALID_KEY) == "2026-03"


def test_the_issue_date_comes_from_digits_one_to_eight() -> None:
    assert issue_date(_VALID_KEY) == date(2026, 3, 15)


def test_the_issue_month_pads_one_digit_months() -> None:
    assert issue_month(make_access_key(date(2025, 1, 31))) == "2025-01"


def test_the_issue_date_of_a_malformed_key_is_rejected() -> None:
    with pytest.raises(ValueError, match="clave de acceso"):
        issue_date("123")


def test_the_issue_date_with_an_impossible_calendar_date_is_rejected() -> None:
    impossible = "3102202601" + _VALID_KEY[10:]

    with pytest.raises(ValueError, match="fecha"):
        issue_date(impossible)
