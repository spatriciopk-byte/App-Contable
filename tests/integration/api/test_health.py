"""Pruebas de integración de GET /health: respuesta pública con estado y versión."""

import pytest
from fastapi.testclient import TestClient

from sri_descargas import __version__
from sri_descargas.interfaces.api.app import create_app

pytestmark = pytest.mark.integration


@pytest.fixture
def cliente() -> TestClient:
    return TestClient(create_app())


@pytest.mark.tc("TC-003")
def test_health_sin_token_responde_200_con_estado_y_version(cliente: TestClient) -> None:
    respuesta = cliente.get("/health")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok", "version": __version__}


@pytest.mark.tc("TC-004")
def test_health_ignora_una_cabecera_authorization_invalida(cliente: TestClient) -> None:
    respuesta = cliente.get("/health", headers={"Authorization": "Basic abc"})

    assert respuesta.status_code == 200


@pytest.mark.tc("TC-022")
def test_health_con_metodo_distinto_de_get_responde_405_con_formato_unico(
    cliente: TestClient,
) -> None:
    respuesta = cliente.post("/health")

    assert respuesta.status_code == 405
    assert respuesta.json()["error"]["code"] == "METHOD_NOT_ALLOWED"


@pytest.mark.tc("TC-023")
def test_openapi_documenta_health_con_resumen_descripcion_y_modelo(
    cliente: TestClient,
) -> None:
    operacion = cliente.get("/openapi.json").json()["paths"]["/health"]["get"]

    assert operacion["summary"]
    assert operacion["description"]
    assert "HealthResponse" in str(operacion["responses"]["200"])
