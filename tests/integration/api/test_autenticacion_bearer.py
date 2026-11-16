"""Pruebas de integración de la autenticación Bearer con un validador simulado."""

import logging

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from sri_descargas.application.enums.token_validation_result_enum import TokenValidationResult
from sri_descargas.interfaces.api.app import create_app
from sri_descargas.interfaces.api.auth import require_token

pytestmark = pytest.mark.integration


class _ValidadorSimulado:
    """Devuelve siempre el resultado indicado y recuerda los tokens que recibió."""

    def __init__(self, resultado: TokenValidationResult) -> None:
        self.resultado = resultado
        self.tokens_recibidos: list[str] = []

    def validate(self, token: str) -> TokenValidationResult:
        self.tokens_recibidos.append(token)
        return self.resultado


def _cliente(validador: _ValidadorSimulado | None = None) -> TestClient:
    app: FastAPI = create_app(validador)

    @app.get("/protegido", dependencies=[Depends(require_token)])
    def ruta_protegida() -> dict[str, str]:
        return {"ok": "si"}

    return TestClient(app)


@pytest.mark.tc("TC-006", "TC-007")
@pytest.mark.parametrize(
    "cabeceras",
    [
        {},
        {"Authorization": ""},
        {"Authorization": "Bearer"},
        {"Authorization": "Bearer "},
        {"Authorization": "Basic abc"},
        {"Authorization": "abc"},
    ],
)
def test_ruta_protegida_sin_token_bearer_responde_401_token_missing(
    cabeceras: dict[str, str],
) -> None:
    respuesta = _cliente().get("/protegido", headers=cabeceras)

    assert respuesta.status_code == 401
    assert respuesta.json()["error"]["code"] == "TOKEN_MISSING"


@pytest.mark.tc("TC-005", "TC-008")
def test_ruta_protegida_con_cualquier_token_no_vacio_responde_200() -> None:
    respuesta = _cliente().get("/protegido", headers={"Authorization": "Bearer lo-que-sea"})

    assert respuesta.status_code == 200


@pytest.mark.tc("TC-005")
def test_esquema_bearer_no_distingue_mayusculas() -> None:
    respuesta = _cliente().get("/protegido", headers={"Authorization": "bearer abc"})

    assert respuesta.status_code == 200


@pytest.mark.tc("TC-010", "TC-011", "TC-012")
@pytest.mark.parametrize(
    ("resultado", "estado", "codigo"),
    [
        (TokenValidationResult.INVALID, 401, "TOKEN_INVALID"),
        (TokenValidationResult.EXPIRED, 401, "TOKEN_EXPIRED"),
        (TokenValidationResult.REVOKED, 401, "TOKEN_REVOKED"),
        (TokenValidationResult.SESSION_INVALID, 401, "SESSION_INVALID"),
        (TokenValidationResult.SESSION_EXPIRED, 401, "SESSION_EXPIRED"),
        (TokenValidationResult.INSUFFICIENT_PERMISSIONS, 403, "INSUFFICIENT_PERMISSIONS"),
    ],
)
def test_resultado_del_validador_se_traduce_al_estado_y_codigo_del_catalogo(
    resultado: TokenValidationResult, estado: int, codigo: str
) -> None:
    validador = _ValidadorSimulado(resultado)

    respuesta = _cliente(validador).get("/protegido", headers={"Authorization": "Bearer abc"})

    assert respuesta.status_code == estado
    assert respuesta.json()["error"]["code"] == codigo


@pytest.mark.tc("TC-017")
def test_el_validador_inyectado_recibe_el_token_sin_el_esquema() -> None:
    validador = _ValidadorSimulado(TokenValidationResult.VALID)

    _cliente(validador).get("/protegido", headers={"Authorization": "Bearer mi-token"})

    assert validador.tokens_recibidos == ["mi-token"]


@pytest.mark.tc("TC-016")
def test_token_no_aparece_en_respuestas_ni_en_logs(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.DEBUG)
    validador = _ValidadorSimulado(TokenValidationResult.EXPIRED)

    respuesta = _cliente(validador).get(
        "/protegido", headers={"Authorization": "Bearer token-secreto-xyz"}
    )

    assert "token-secreto-xyz" not in respuesta.text
    assert "token-secreto-xyz" not in caplog.text
