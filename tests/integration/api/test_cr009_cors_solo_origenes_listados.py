"""Verifica api/CR-009: CORS solo para los orígenes de ``allowed_origins``."""

import pytest
from fastapi.testclient import TestClient

from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.interfaces.api.app import create_app

pytestmark = pytest.mark.integration

ALLOW_ORIGIN = "access-control-allow-origin"


def _client(origins: tuple[str, ...]) -> TestClient:
    allowlist = Allowlist(allowed_origins=origins, allowed_hosts=("localhost",))
    return TestClient(create_app(allowlist=allowlist), base_url="http://localhost")


@pytest.mark.tc("TC-026", "WI-003/TC-001")
def test_origen_listado_recibe_cabeceras_cors_solo_para_si_mismo() -> None:
    client = _client(("http://localhost:3000", "http://localhost:4000"))

    first = client.get("/health", headers={"Origin": "http://localhost:3000"})
    second = client.get("/health", headers={"Origin": "http://localhost:4000"})

    assert first.headers[ALLOW_ORIGIN] == "http://localhost:3000"
    assert second.headers[ALLOW_ORIGIN] == "http://localhost:4000"


@pytest.mark.tc("TC-027", "WI-003/TC-001")
def test_origen_no_listado_no_recibe_cabeceras_cors() -> None:
    client = _client(("http://localhost:3000",))

    response = client.get("/health", headers={"Origin": "http://localhost:5000"})

    assert response.status_code == 200
    assert ALLOW_ORIGIN not in response.headers


@pytest.mark.tc("WI-003/TC-002")
@pytest.mark.parametrize("origin", ["https://localhost:3000", "http://localhost:3001"])
def test_origen_con_esquema_o_puerto_distinto_no_recibe_cabeceras_cors(origin: str) -> None:
    client = _client(("http://localhost:3000",))

    assert ALLOW_ORIGIN not in client.get("/health", headers={"Origin": origin}).headers


@pytest.mark.tc("TC-028")
def test_lista_vacia_no_permite_ningun_origen() -> None:
    client = _client(())

    response = client.get("/health", headers={"Origin": "http://localhost:3000"})

    assert response.status_code == 200
    assert ALLOW_ORIGIN not in response.headers


@pytest.mark.tc("TC-026", "TC-027")
def test_el_preflight_solo_se_concede_al_origen_listado() -> None:
    client = _client(("http://localhost:3000",))
    request = {"Access-Control-Request-Method": "GET"}

    allowed = client.options("/health", headers={"Origin": "http://localhost:3000", **request})
    blocked = client.options("/health", headers={"Origin": "http://localhost:5000", **request})

    assert allowed.headers[ALLOW_ORIGIN] == "http://localhost:3000"
    assert ALLOW_ORIGIN not in blocked.headers


@pytest.mark.tc("WI-003/TC-010")
def test_nunca_se_responde_con_comodin() -> None:
    client = _client(("http://localhost:3000",))

    response = client.get("/health", headers={"Origin": "http://localhost:3000"})

    assert response.headers[ALLOW_ORIGIN] != "*"
