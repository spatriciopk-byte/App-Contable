"""Pruebas de integración de los clientes httpx con guardián (respuestas simuladas con respx)."""

import asyncio
import logging

import httpx
import pytest
import respx

from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.domain.outbound_url_guard import OutboundUrlBlockedError, OutboundUrlGuard
from sri_descargas.infrastructure.http.guarded_http_client import (
    create_guarded_async_client,
    create_guarded_client,
)

pytestmark = pytest.mark.integration

ALLOWED_URL = "https://cel.sri.gob.ec/a"
BLOCKED_URL = "https://otro.example.com/b"


@pytest.fixture
def guard() -> OutboundUrlGuard:
    return OutboundUrlGuard(Allowlist(allowed_domains=("cel.sri.gob.ec",)))


@pytest.mark.tc("WI-003/TC-005")
def test_el_cliente_permite_un_dominio_listado(guard: OutboundUrlGuard) -> None:
    with respx.mock:
        route = respx.get(ALLOWED_URL).mock(return_value=httpx.Response(200, text="ok"))
        with create_guarded_client(guard) as client:
            response = client.get(ALLOWED_URL)

    assert response.text == "ok"
    assert route.call_count == 1


@pytest.mark.tc("WI-003/TC-006")
def test_el_cliente_bloquea_un_dominio_no_listado_sin_realizar_ninguna_conexion(
    guard: OutboundUrlGuard,
) -> None:
    with respx.mock(assert_all_called=False) as mock:
        route = mock.get(BLOCKED_URL).mock(return_value=httpx.Response(200))
        with create_guarded_client(guard) as client, pytest.raises(OutboundUrlBlockedError):
            client.get(BLOCKED_URL)

    assert route.call_count == 0
    assert len(mock.calls) == 0


@pytest.mark.tc("WI-003/TC-008")
def test_una_redireccion_a_un_dominio_no_listado_se_bloquea_en_el_segundo_salto(
    guard: OutboundUrlGuard,
) -> None:
    with respx.mock(assert_all_called=False) as mock:
        first = mock.get(ALLOWED_URL).mock(
            return_value=httpx.Response(302, headers={"location": BLOCKED_URL})
        )
        second = mock.get(BLOCKED_URL).mock(return_value=httpx.Response(200))
        with (
            create_guarded_client(guard, follow_redirects=True) as client,
            pytest.raises(OutboundUrlBlockedError),
        ):
            client.get(ALLOWED_URL)

    assert first.call_count == 1
    assert second.call_count == 0


@pytest.mark.tc("WI-003/TC-009")
def test_el_bloqueo_se_registra_con_el_dominio_y_sin_datos_sensibles(
    guard: OutboundUrlGuard, caplog: pytest.LogCaptureFixture
) -> None:
    credentials = ":".join(("usuario", "clave"))
    sensitive_url = f"https://{credentials}@otro.example.com/ruta?token=abc123"
    with (
        respx.mock(assert_all_called=False),
        caplog.at_level(logging.WARNING),
        create_guarded_client(guard) as client,
        pytest.raises(OutboundUrlBlockedError),
    ):
        client.get(sensitive_url)

    registered = " ".join(record.getMessage() for record in caplog.records)
    assert "otro.example.com" in registered
    for sensitive in ("usuario", "clave", "token", "abc123"):
        assert sensitive not in registered


@pytest.mark.tc("WI-003/TC-006")
def test_el_cliente_asincrono_aplica_el_mismo_guardian(guard: OutboundUrlGuard) -> None:
    async def scenario() -> None:
        async with create_guarded_async_client(guard) as client:
            await client.get(ALLOWED_URL)
            with pytest.raises(OutboundUrlBlockedError):
                await client.get(BLOCKED_URL)

    with respx.mock(assert_all_called=False) as mock:
        allowed = mock.get(ALLOWED_URL).mock(return_value=httpx.Response(200))
        blocked = mock.get(BLOCKED_URL).mock(return_value=httpx.Response(200))
        asyncio.run(scenario())

    assert allowed.call_count == 1
    assert blocked.call_count == 0
