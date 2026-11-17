"""Pruebas unitarias del cliente SOAP de autorización: sobre, lectura y fallos (HTTP simulado)."""

import httpx
import pytest
import respx
from lxml import etree

from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.domain.authorization_errors import (
    AuthorizationServiceError,
    TransientAuthorizationError,
)
from sri_descargas.domain.outbound_url_guard import OutboundUrlBlockedError, OutboundUrlGuard
from sri_descargas.infrastructure.sri_web_service.soap_authorization_client import (
    DEFAULT_SERVICE_URL,
    SoapAuthorizationClient,
    create_authorization_client,
)
from tests.unit.soap_fixtures import KEYS, load_soap

_URL = DEFAULT_SERVICE_URL
_GUARD = OutboundUrlGuard(Allowlist(allowed_domains=("cel.sri.gob.ec",)))


def _client(**options: object) -> SoapAuthorizationClient:
    return create_authorization_client(_GUARD, **options)  # type: ignore[arg-type]


def _ok(name: str) -> httpx.Response:
    return httpx.Response(200, text=load_soap(name), headers={"Content-Type": "text/xml"})


@respx.mock
def test_the_request_is_a_soap_envelope_with_the_access_key() -> None:
    route = respx.post(_URL).mock(return_value=_ok("autorizado_factura_1.1.0.xml"))

    _client().authorize(KEYS["autorizado_v110"])

    request = route.calls.last.request
    assert request.headers["Content-Type"].startswith("text/xml")
    body = etree.fromstring(request.content)
    key = body.xpath("//*[local-name()='claveAccesoComprobante']/text()")
    assert key == [KEYS["autorizado_v110"]]
    assert body.xpath("//*[local-name()='autorizacionComprobante']")


@pytest.mark.parametrize(
    ("fixture", "key"),
    [
        ("autorizado_factura_1.1.0.xml", "autorizado_v110"),
        ("autorizado_factura_2.1.0.xml", "autorizado_v210"),
    ],
)
@respx.mock
def test_an_authorized_response_is_read_with_its_voucher_for_both_xml_versions(
    fixture: str, key: str
) -> None:
    respx.post(_URL).mock(return_value=_ok(fixture))

    response = _client().authorize(KEYS[key])

    assert response.status == "AUTORIZADO"
    assert response.authorization_number == KEYS[key]
    assert response.authorization_date == "2026-10-21T09:15:30-05:00"
    assert response.environment == "PRODUCCIÓN"
    assert response.voucher_xml is not None
    assert response.voucher_xml.startswith("<?xml")
    assert f"<claveAcceso>{KEYS[key]}</claveAcceso>" in response.voucher_xml
    assert response.messages == ()


@respx.mock
def test_a_not_authorized_response_keeps_the_sri_message() -> None:
    respx.post(_URL).mock(return_value=_ok("no_autorizado.xml"))

    response = _client().authorize(KEYS["no_autorizado"])

    assert response.status == "NO AUTORIZADO"
    assert [(m.identifier, m.message, m.additional_info) for m in response.messages] == [
        ("39", "FIRMA INVALIDA", "La firma del comprobante no es valida")
    ]


@respx.mock
def test_a_rejected_response_for_an_out_of_range_key_carries_message_80() -> None:
    respx.post(_URL).mock(return_value=_ok("rechazada_fecha_fuera_de_rango.xml"))

    response = _client().authorize(KEYS["fuera_de_rango"])

    assert response.status == "RECHAZADA"
    assert response.messages[0].identifier == "80"
    assert response.messages[0].additional_info is not None


@respx.mock
def test_a_response_without_authorizations_has_no_status() -> None:
    respx.post(_URL).mock(return_value=_ok("sin_resultados.xml"))

    response = _client().authorize(KEYS["autorizado_v110"])

    assert response.status is None
    assert response.voucher_xml is None
    assert response.messages == ()


@pytest.mark.parametrize("status", [302, 301, 429, 500, 502, 503, 504])
@respx.mock
def test_redirects_throttling_and_server_errors_are_transient(status: int) -> None:
    respx.post(_URL).mock(
        return_value=httpx.Response(status, headers={"Location": "https://181.113.227.222/ws"})
    )

    with pytest.raises(TransientAuthorizationError):
        _client().authorize(KEYS["autorizado_v110"])


@respx.mock
def test_a_redirect_is_never_followed() -> None:
    respx.post(_URL).mock(
        return_value=httpx.Response(302, headers={"Location": "https://181.113.227.222/ws"})
    )
    followed = respx.post("https://181.113.227.222/ws").mock(return_value=_ok("sin_resultados.xml"))

    with pytest.raises(TransientAuthorizationError):
        _client().authorize(KEYS["autorizado_v110"])

    assert not followed.called


@pytest.mark.parametrize(
    "failure",
    [httpx.ReadTimeout("lento"), httpx.ConnectTimeout("lento"), httpx.ConnectError("sin red")],
)
@respx.mock
def test_timeouts_and_network_errors_are_transient(failure: Exception) -> None:
    respx.post(_URL).mock(side_effect=failure)

    with pytest.raises(TransientAuthorizationError):
        _client().authorize(KEYS["autorizado_v110"])


@pytest.mark.parametrize("status", [400, 401, 403, 404])
@respx.mock
def test_other_client_errors_are_definitive(status: int) -> None:
    respx.post(_URL).mock(return_value=httpx.Response(status))

    with pytest.raises(AuthorizationServiceError):
        _client().authorize(KEYS["autorizado_v110"])


@respx.mock
def test_a_soap_fault_is_a_definitive_service_error() -> None:
    respx.post(_URL).mock(return_value=_ok("fallo_soap.xml"))

    with pytest.raises(AuthorizationServiceError, match="Error interno"):
        _client().authorize(KEYS["autorizado_v110"])


@respx.mock
def test_an_unreadable_body_is_transient() -> None:
    respx.post(_URL).mock(return_value=httpx.Response(200, text="<html>mantenimiento"))

    with pytest.raises(TransientAuthorizationError):
        _client().authorize(KEYS["autorizado_v110"])


@respx.mock
def test_external_entities_in_the_response_are_not_expanded() -> None:
    hostile = (
        '<?xml version="1.0"?><!DOCTYPE x [<!ENTITY e SYSTEM "file:///etc/passwd">]>'
        "<Envelope><Body>&e;</Body></Envelope>"
    )
    respx.post(_URL).mock(return_value=httpx.Response(200, text=hostile))

    with pytest.raises((TransientAuthorizationError, AuthorizationServiceError)):
        _client().authorize(KEYS["autorizado_v110"])


@respx.mock
def test_a_domain_outside_the_allowlist_is_blocked_and_not_requested() -> None:
    route = respx.post("https://otro.example.com/ws").mock(return_value=_ok("sin_resultados.xml"))
    client = create_authorization_client(_GUARD, service_url="https://otro.example.com/ws")

    with pytest.raises(OutboundUrlBlockedError):
        client.authorize(KEYS["autorizado_v110"])

    assert not route.called


@respx.mock
def test_the_service_url_can_be_changed_in_one_place() -> None:
    route = respx.post("https://cel.sri.gob.ec/otra/ruta").mock(
        return_value=_ok("sin_resultados.xml")
    )

    create_authorization_client(_GUARD, service_url="https://cel.sri.gob.ec/otra/ruta").authorize(
        KEYS["autorizado_v110"]
    )

    assert route.called
