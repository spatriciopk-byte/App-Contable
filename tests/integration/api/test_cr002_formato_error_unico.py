"""Verifica api/CR-002: toda respuesta de error usa el formato único con un código del catálogo."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.interfaces.api.app import create_app
from sri_descargas.interfaces.api.errors import ERROR_REGISTRY, ApiError

from .api_inspection import (
    api_operations,
    call_operation,
    error_body_problems,
)

pytestmark = pytest.mark.integration

_HTTP_CODES = [code for code, spec in ERROR_REGISTRY.items() if spec.http_status is not None]


def _app_con_rutas_de_error() -> FastAPI:
    app = create_app()

    @app.get("/lanzar-error/{codigo}")
    def lanzar_error(codigo: str) -> None:
        raise ApiError(ErrorCode(codigo))

    return app


@pytest.mark.tc("TC-013")
@pytest.mark.parametrize("codigo", _HTTP_CODES)
def test_cada_codigo_http_del_catalogo_responde_con_el_formato_unico(codigo: ErrorCode) -> None:
    cliente = TestClient(_app_con_rutas_de_error(), raise_server_exceptions=False)

    respuesta = cliente.get(f"/lanzar-error/{codigo.value}")

    assert respuesta.status_code == ERROR_REGISTRY[codigo].http_status
    assert error_body_problems(respuesta.json()) == []
    assert respuesta.json()["error"]["code"] == codigo.value


@pytest.mark.tc("TC-013", "TC-021", "TC-022")
def test_errores_de_ruta_inexistente_y_metodo_no_permitido_usan_el_formato_unico() -> None:
    cliente = TestClient(create_app(), raise_server_exceptions=False)

    inexistente = cliente.get("/no-existe")
    no_permitido = cliente.request("PATCH", "/health")

    assert (inexistente.status_code, no_permitido.status_code) == (404, 405)
    assert error_body_problems(inexistente.json()) == []
    assert error_body_problems(no_permitido.json()) == []


@pytest.mark.tc("TC-013")
def test_errores_sin_token_de_todas_las_rutas_protegidas_usan_el_formato_unico() -> None:
    app = create_app()
    cliente = TestClient(app, raise_server_exceptions=False)
    problemas = []
    for metodo, ruta in api_operations(app):
        if ruta == "/health":
            continue
        respuesta = call_operation(cliente, metodo, ruta)
        problemas.extend(f"{metodo} {ruta}: {p}" for p in error_body_problems(respuesta.json()))

    assert problemas == []


def test_el_chequeo_detecta_un_cuerpo_de_error_fuera_del_formato() -> None:
    # Control negativo: formatos que la API nunca debe producir
    assert error_body_problems({"detail": "no encontrado"}) != []
    assert error_body_problems({"error": {"code": "INVENTADO", "message": "x"}}) != []
    assert error_body_problems({"error": {"code": "JOB_NOT_FOUND", "message": ""}}) != []
    assert (
        error_body_problems({"error": {"code": "JOB_NOT_FOUND", "message": "x", "trace": 1}}) != []
    )
