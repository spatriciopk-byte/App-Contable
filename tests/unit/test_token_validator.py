"""Pruebas unitarias del puerto TokenValidator y de sus resultados de validación."""

import pytest

from sri_descargas.application.enums.token_validation_result_enum import TokenValidationResult
from sri_descargas.application.ports.token_validator import TokenValidator


class _ValidadorSimulado:
    """Validador de prueba que devuelve siempre el resultado indicado."""

    def __init__(self, resultado: TokenValidationResult) -> None:
        self._resultado = resultado

    def validate(self, token: str) -> TokenValidationResult:
        return self._resultado


@pytest.mark.tc("TC-017")
def test_resultados_del_puerto_cubren_el_catalogo_de_token_y_sesion() -> None:
    # Los siete resultados corresponden a los códigos de error de token y sesión del catálogo
    nombres = {resultado.name for resultado in TokenValidationResult}

    assert nombres == {
        "VALID",
        "INVALID",
        "EXPIRED",
        "REVOKED",
        "SESSION_INVALID",
        "SESSION_EXPIRED",
        "INSUFFICIENT_PERMISSIONS",
    }


@pytest.mark.tc("TC-008")
def test_resultado_valido_es_el_unico_que_autoriza() -> None:
    # Solo VALID significa que la petición puede continuar
    autorizan = [r for r in TokenValidationResult if r.is_valid]

    assert autorizan == [TokenValidationResult.VALID]


@pytest.mark.tc("TC-017")
def test_un_validador_simulado_cumple_el_contrato_del_puerto() -> None:
    # El puerto es un protocolo: cualquier objeto con validate() lo cumple
    validador: TokenValidator = _ValidadorSimulado(TokenValidationResult.EXPIRED)

    assert validador.validate("cualquier-token") is TokenValidationResult.EXPIRED
