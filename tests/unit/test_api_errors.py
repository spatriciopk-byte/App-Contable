"""Pruebas unitarias del catálogo de errores y del formato único de respuesta de error de la API."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.interfaces.api.errors import (
    ERROR_REGISTRY,
    ApiError,
    register_error_handlers,
)

CODIGOS_DEL_CATALOGO = {
    "TOKEN_MISSING",
    "TOKEN_INVALID",
    "TOKEN_EXPIRED",
    "TOKEN_REVOKED",
    "SESSION_INVALID",
    "SESSION_EXPIRED",
    "INSUFFICIENT_PERMISSIONS",
    "INVALID_PARAMETERS",
    "HOST_NOT_ALLOWED",
    "JOB_IN_PROGRESS",
    "JOB_NOT_FOUND",
    "JOB_ALREADY_FINISHED",
    "JOB_NOT_RETRYABLE",
    "INVALID_LISTING_FILE",
    "LISTING_IDENTIFICATION_MISMATCH",
    "LISTING_TOO_LARGE",
    "ROUTE_NOT_FOUND",
    "METHOD_NOT_ALLOWED",
    "INTERNAL_ERROR",
    "SRI_CREDENTIALS_REJECTED",
    "SRI_UNAVAILABLE",
    "CAPTCHA_TIMEOUT",
    "STORAGE_ERROR",
}

ESTADO_HTTP_ESPERADO = {
    ErrorCode.HOST_NOT_ALLOWED: 400,
    ErrorCode.TOKEN_MISSING: 401,
    ErrorCode.TOKEN_INVALID: 401,
    ErrorCode.TOKEN_EXPIRED: 401,
    ErrorCode.TOKEN_REVOKED: 401,
    ErrorCode.SESSION_INVALID: 401,
    ErrorCode.SESSION_EXPIRED: 401,
    ErrorCode.INSUFFICIENT_PERMISSIONS: 403,
    ErrorCode.LISTING_TOO_LARGE: 413,
    ErrorCode.JOB_NOT_FOUND: 404,
    ErrorCode.ROUTE_NOT_FOUND: 404,
    ErrorCode.METHOD_NOT_ALLOWED: 405,
    ErrorCode.JOB_IN_PROGRESS: 409,
    ErrorCode.JOB_ALREADY_FINISHED: 409,
    ErrorCode.JOB_NOT_RETRYABLE: 409,
    ErrorCode.INVALID_PARAMETERS: 422,
    ErrorCode.INVALID_LISTING_FILE: 422,
    ErrorCode.LISTING_IDENTIFICATION_MISMATCH: 422,
    ErrorCode.INTERNAL_ERROR: 500,
}

CODIGOS_DE_EJECUCION = {
    ErrorCode.SRI_CREDENTIALS_REJECTED,
    ErrorCode.SRI_UNAVAILABLE,
    ErrorCode.CAPTCHA_TIMEOUT,
    ErrorCode.STORAGE_ERROR,
}


class _Cuerpo(BaseModel):
    nombre: str
    cantidad: int


def _crear_app() -> FastAPI:
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/error/{codigo}")
    def lanzar_error(codigo: str) -> None:
        raise ApiError(ErrorCode(codigo))

    @app.get("/error-con-detalle")
    def lanzar_error_con_detalle() -> None:
        raise ApiError(
            ErrorCode.JOB_IN_PROGRESS,
            details={"active_job": {"job_id": "abc", "percentage": 21}},
        )

    @app.get("/error-con-mensaje")
    def lanzar_error_con_mensaje() -> None:
        raise ApiError(ErrorCode.JOB_NOT_FOUND, "Mensaje propio en español.")

    @app.post("/validar")
    def validar(cuerpo: _Cuerpo) -> dict[str, str]:
        return {"nombre": cuerpo.nombre}

    @app.get("/http/{estado}")
    def lanzar_http(estado: int) -> None:
        raise StarletteHTTPException(status_code=estado)

    @app.get("/fallo")
    def fallar() -> None:
        raise RuntimeError("detalle interno secreto")

    return app


@pytest.fixture
def cliente() -> TestClient:
    return TestClient(_crear_app(), raise_server_exceptions=False)


@pytest.mark.tc("TC-013")
def test_catalogo_de_codigos_coincide_con_la_seccion_8_1_del_srs() -> None:
    assert {codigo.value for codigo in ErrorCode} == CODIGOS_DEL_CATALOGO


@pytest.mark.tc("TC-013")
def test_todo_codigo_del_catalogo_tiene_especificacion_en_el_registro() -> None:
    # Un código nuevo sin entrada en el registro es un error de configuración
    assert set(ERROR_REGISTRY) == set(ErrorCode)


@pytest.mark.tc("TC-013")
@pytest.mark.parametrize(("codigo", "estado"), list(ESTADO_HTTP_ESPERADO.items()))
def test_error_http_responde_con_el_estado_y_el_formato_unico(
    cliente: TestClient, codigo: ErrorCode, estado: int
) -> None:
    respuesta = cliente.get(f"/error/{codigo.value}")

    assert respuesta.status_code == estado
    cuerpo = respuesta.json()
    assert set(cuerpo) == {"error"}
    assert cuerpo["error"]["code"] == codigo.value
    assert cuerpo["error"]["message"].strip()
    assert "details" not in cuerpo["error"]


@pytest.mark.tc("TC-013")
@pytest.mark.parametrize("codigo", sorted(CODIGOS_DE_EJECUCION))
def test_codigo_de_ejecucion_no_tiene_estado_http_pero_si_mensaje(codigo: ErrorCode) -> None:
    especificacion = ERROR_REGISTRY[codigo]

    assert especificacion.http_status is None
    assert especificacion.message.strip()


@pytest.mark.tc("TC-013")
@pytest.mark.parametrize("codigo", list(ErrorCode))
def test_mensaje_por_defecto_esta_en_espanol_y_sin_trazas(codigo: ErrorCode) -> None:
    mensaje = ERROR_REGISTRY[codigo].message

    assert mensaje.endswith(".")
    assert "Traceback" not in mensaje
    assert "Exception" not in mensaje


@pytest.mark.tc("TC-014")
def test_api_error_con_detalle_incluye_details_en_la_respuesta(cliente: TestClient) -> None:
    respuesta = cliente.get("/error-con-detalle")

    assert respuesta.status_code == 409
    error = respuesta.json()["error"]
    assert error["code"] == "JOB_IN_PROGRESS"
    assert error["details"] == {"active_job": {"job_id": "abc", "percentage": 21}}


@pytest.mark.tc("TC-013")
def test_api_error_con_mensaje_propio_lo_usa_en_lugar_del_mensaje_por_defecto(
    cliente: TestClient,
) -> None:
    respuesta = cliente.get("/error-con-mensaje")

    assert respuesta.json()["error"]["message"] == "Mensaje propio en español."


@pytest.mark.tc("TC-013")
def test_validacion_de_entrada_responde_422_invalid_parameters_sin_repetir_valores(
    cliente: TestClient,
) -> None:
    respuesta = cliente.post("/validar", json={"nombre": "valor-secreto-123", "cantidad": "abc"})

    assert respuesta.status_code == 422
    error = respuesta.json()["error"]
    assert error["code"] == "INVALID_PARAMETERS"
    assert "cantidad" in error["message"]
    assert "valor-secreto-123" not in respuesta.text
    assert "abc" not in respuesta.text


@pytest.mark.tc("TC-013")
def test_campo_obligatorio_ausente_responde_422_nombrando_el_campo(cliente: TestClient) -> None:
    respuesta = cliente.post("/validar", json={"cantidad": 3})

    assert respuesta.status_code == 422
    assert "nombre" in respuesta.json()["error"]["message"]


@pytest.mark.tc("TC-013")
def test_cuerpo_que_no_es_json_responde_422_invalid_parameters(cliente: TestClient) -> None:
    respuesta = cliente.post(
        "/validar", content="no es json", headers={"Content-Type": "application/json"}
    )

    assert respuesta.status_code == 422
    assert respuesta.json()["error"]["code"] == "INVALID_PARAMETERS"


@pytest.mark.tc("TC-021")
def test_ruta_inexistente_responde_404_route_not_found(cliente: TestClient) -> None:
    respuesta = cliente.get("/no-existe")

    assert respuesta.status_code == 404
    assert respuesta.json()["error"]["code"] == "ROUTE_NOT_FOUND"


@pytest.mark.tc("TC-022")
def test_metodo_no_permitido_responde_405_method_not_allowed(cliente: TestClient) -> None:
    respuesta = cliente.delete("/validar")

    assert respuesta.status_code == 405
    assert respuesta.json()["error"]["code"] == "METHOD_NOT_ALLOWED"


@pytest.mark.tc("TC-015")
def test_error_inesperado_responde_500_internal_error_sin_trazas_ni_detalles(
    cliente: TestClient,
) -> None:
    respuesta = cliente.get("/fallo")

    assert respuesta.status_code == 500
    error = respuesta.json()["error"]
    assert error["code"] == "INTERNAL_ERROR"
    assert "detalle interno secreto" not in respuesta.text
    assert "RuntimeError" not in respuesta.text
    assert "Traceback" not in respuesta.text


@pytest.mark.tc("TC-013")
def test_excepcion_http_de_cliente_desconocida_responde_422_invalid_parameters(
    cliente: TestClient,
) -> None:
    respuesta = cliente.get("/http/400")

    assert respuesta.status_code == 422
    assert respuesta.json()["error"]["code"] == "INVALID_PARAMETERS"


@pytest.mark.tc("TC-013")
def test_excepcion_http_de_servidor_responde_500_internal_error(cliente: TestClient) -> None:
    respuesta = cliente.get("/http/503")

    assert respuesta.status_code == 500
    assert respuesta.json()["error"]["code"] == "INTERNAL_ERROR"
