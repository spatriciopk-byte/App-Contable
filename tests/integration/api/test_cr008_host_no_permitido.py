"""Verifica api/CR-008: una petición con ``Host`` fuera de ``allowed_hosts`` se rechaza."""

import asyncio
from typing import Any

import pytest
from fastapi.testclient import TestClient

from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.interfaces.api.allowed_hosts import AllowedHostsMiddleware
from sri_descargas.interfaces.api.app import create_app

pytestmark = pytest.mark.integration


@pytest.fixture
def client() -> TestClient:
    allowlist = Allowlist(allowed_hosts=("127.0.0.1", "localhost"))
    return TestClient(create_app(allowlist=allowlist), base_url="http://localhost")


@pytest.mark.tc("TC-025", "WI-003/TC-003")
def test_host_no_listado_responde_400_con_el_formato_unico(client: TestClient) -> None:
    response = client.get("/health", headers={"Host": "evil.example.com"})

    assert response.status_code == 400
    body = response.json()
    assert body["error"]["code"] == "HOST_NOT_ALLOWED"
    assert "evil.example.com" not in response.text
    assert set(body["error"]) == {"code", "message"}


@pytest.mark.tc("WI-003/TC-003")
def test_el_rechazo_ocurre_antes_de_exigir_el_token(client: TestClient) -> None:
    response = client.get("/v1/downloads/x", headers={"Host": "evil.example.com"})

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "HOST_NOT_ALLOWED"


@pytest.mark.tc("TC-025", "WI-003/TC-004")
@pytest.mark.parametrize("host", ["localhost:8765", "127.0.0.1:8765", "localhost", "LOCALHOST"])
def test_host_listado_con_o_sin_puerto_se_atiende(client: TestClient, host: str) -> None:
    assert client.get("/health", headers={"Host": host}).status_code == 200


@pytest.mark.tc("WI-003/TC-004")
def test_un_nombre_con_sufijo_enganoso_se_rechaza(client: TestClient) -> None:
    response = client.get("/health", headers={"Host": "localhost.evil.example.com"})

    assert response.status_code == 400


@pytest.mark.tc("WI-003/TC-003")
def test_sin_lista_blanca_no_se_restringe_el_host() -> None:
    # Solo las pruebas crean la aplicación sin lista; el arranque siempre la inyecta
    client = TestClient(create_app())

    assert client.get("/health").status_code == 200


@pytest.mark.tc("WI-003/TC-003")
def test_el_middleware_deja_pasar_los_eventos_que_no_son_peticiones_http() -> None:
    reached: list[str] = []

    async def inner(scope: dict[str, Any], receive: Any, send: Any) -> None:
        reached.append(scope["type"])

    middleware = AllowedHostsMiddleware(inner, Allowlist(allowed_hosts=("localhost",)))  # type: ignore[arg-type]

    asyncio.run(middleware({"type": "lifespan"}, None, None))  # type: ignore[arg-type]

    assert reached == ["lifespan"]
