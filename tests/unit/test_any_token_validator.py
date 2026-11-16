"""Pruebas unitarias del validador inicial que acepta cualquier token no vacío."""

import pytest

from sri_descargas.application.enums.token_validation_result_enum import TokenValidationResult
from sri_descargas.infrastructure.auth.any_token_validator import AnyTokenValidator


@pytest.mark.tc("TC-008")
@pytest.mark.parametrize("token", ["abc", "token-de-prueba", "x" * 500, "con espacios internos"])
def test_validate_con_token_no_vacio_devuelve_valido(token: str) -> None:
    resultado = AnyTokenValidator().validate(token)

    assert resultado is TokenValidationResult.VALID


@pytest.mark.tc("TC-009")
@pytest.mark.parametrize("token", ["", " ", "   ", "\t", "\n"])
def test_validate_con_token_vacio_o_solo_espacios_devuelve_invalido(token: str) -> None:
    resultado = AnyTokenValidator().validate(token)

    assert resultado is TokenValidationResult.INVALID


@pytest.mark.tc("TC-016")
def test_validate_no_registra_el_token_en_logs(caplog: pytest.LogCaptureFixture) -> None:
    # El token es un secreto: no debe aparecer en ningún registro
    caplog.set_level("DEBUG")

    AnyTokenValidator().validate("secreto-que-no-debe-aparecer")

    assert "secreto-que-no-debe-aparecer" not in caplog.text
