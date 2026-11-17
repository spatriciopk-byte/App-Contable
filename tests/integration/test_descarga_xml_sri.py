"""Integración de la descarga del XML: cliente SOAP, reintentos, clasificación y almacenamiento.

Usa respuestas grabadas (sintéticas) del web service del SRI y HTTP simulado con respx; no hay
conexión a internet.
"""

from pathlib import Path

import httpx
import pytest
import respx
from lxml import etree

from sri_descargas.application.use_cases.download_voucher_xml import DownloadVoucherXml, KeyResult
from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.outbound_url_guard import OutboundUrlBlockedError, OutboundUrlGuard
from sri_descargas.infrastructure.filesystem.output_layout import OutputLayout
from sri_descargas.infrastructure.filesystem.xml_voucher_store import XmlVoucherStore
from sri_descargas.infrastructure.http.retry_policy import RetryingAuthorizationService, RetryPolicy
from sri_descargas.infrastructure.sri_web_service.soap_authorization_client import (
    DEFAULT_SERVICE_URL,
    create_authorization_client,
)
from tests.unit.soap_fixtures import KEYS, load_soap

pytestmark = pytest.mark.integration

_RUC = "1790012345001"
_GUARD = OutboundUrlGuard(Allowlist(allowed_domains=("cel.sri.gob.ec",)))
_REDIRECT = httpx.Response(302, headers={"Location": "https://181.113.227.222/ws"})


def _ok(name: str) -> httpx.Response:
    return httpx.Response(200, text=load_soap(name), headers={"Content-Type": "text/xml"})


class _Setup:
    """Cadena real de la descarga con la espera de los reintentos anotada, sin esperar."""

    def __init__(self, tmp_path: Path, service_url: str = DEFAULT_SERVICE_URL) -> None:
        self.waits: list[float] = []
        client = create_authorization_client(_GUARD, service_url=service_url)
        authorization = RetryingAuthorizationService(client, RetryPolicy(sleep=self.waits.append))
        self.store = XmlVoucherStore(OutputLayout(tmp_path))
        self.use_case = DownloadVoucherXml(authorization, self.store)
        self.root = tmp_path

    def download(self, key: str) -> KeyResult:
        return self.use_case.execute(_RUC, key)

    def xml_file(self, key: str, month: str = "2026-10") -> Path:
        return self.root / _RUC / month / "xml" / f"{key}.xml"


@respx.mock
def test_an_authorized_key_is_saved_in_its_issue_month(tmp_path: Path) -> None:
    route = respx.post(DEFAULT_SERVICE_URL).mock(return_value=_ok("autorizado_factura_1.1.0.xml"))
    setup, key = _Setup(tmp_path), KEYS["autorizado_v110"]

    result = setup.download(key)

    assert (result.downloaded, result.attempts, route.call_count) == (True, 1, 1)
    saved = etree.parse(str(setup.xml_file(key))).getroot()
    assert saved.findtext("estado") == "AUTORIZADO"
    voucher = etree.fromstring((saved.findtext("comprobante") or "").encode())
    assert voucher.get("version") == "1.1.0"


@respx.mock
def test_both_observed_xml_versions_are_saved(tmp_path: Path) -> None:
    respx.post(DEFAULT_SERVICE_URL).mock(
        side_effect=[_ok("autorizado_factura_1.1.0.xml"), _ok("autorizado_factura_2.1.0.xml")]
    )
    setup = _Setup(tmp_path)

    first = setup.download(KEYS["autorizado_v110"])
    second = setup.download(KEYS["autorizado_v210"])

    assert first.downloaded and second.downloaded
    assert setup.xml_file(KEYS["autorizado_v110"]).is_file()
    assert setup.xml_file(KEYS["autorizado_v210"]).is_file()


@respx.mock
def test_a_not_authorized_key_is_reported_with_the_sri_message_and_nothing_is_saved(
    tmp_path: Path,
) -> None:
    respx.post(DEFAULT_SERVICE_URL).mock(return_value=_ok("no_autorizado.xml"))
    setup, key = _Setup(tmp_path), KEYS["no_autorizado"]

    result = setup.download(key)

    missing = result.not_downloaded
    assert missing is not None
    assert (missing.status, missing.reason) == (KeyFinalStatus.NOT_AUTHORIZED, "NO AUTORIZADO")
    assert missing.sri_message is not None
    assert (missing.sri_message.identifier, missing.sri_message.message) == ("39", "FIRMA INVALIDA")
    assert not setup.xml_file(key, "2026-11").exists()


@respx.mock
def test_message_80_leaves_the_key_missing_as_out_of_range(tmp_path: Path) -> None:
    respx.post(DEFAULT_SERVICE_URL).mock(return_value=_ok("rechazada_fecha_fuera_de_rango.xml"))

    result = _Setup(tmp_path).download(KEYS["fuera_de_rango"])

    missing = result.not_downloaded
    assert missing is not None
    assert (missing.status, missing.reason) == (KeyFinalStatus.MISSING, "DATE_OUT_OF_RANGE")
    assert missing.sri_message is not None
    assert missing.sri_message.identifier == "80"


@respx.mock
def test_a_response_without_authorizations_leaves_the_key_missing_as_not_found(
    tmp_path: Path,
) -> None:
    respx.post(DEFAULT_SERVICE_URL).mock(return_value=_ok("sin_resultados.xml"))

    result = _Setup(tmp_path).download(KEYS["autorizado_v110"])

    assert result.not_downloaded is not None
    assert result.not_downloaded.reason == "NOT_FOUND"


@respx.mock
def test_a_transient_redirect_is_retried_and_the_key_is_downloaded(tmp_path: Path) -> None:
    route = respx.post(DEFAULT_SERVICE_URL).mock(
        side_effect=[_REDIRECT, _ok("autorizado_factura_1.1.0.xml")]
    )
    setup = _Setup(tmp_path)

    result = setup.download(KEYS["autorizado_v110"])

    assert (result.downloaded, result.attempts, route.call_count) == (True, 2, 2)
    assert setup.waits == [1]


@respx.mock
def test_when_the_retries_run_out_the_key_is_missing_with_the_network_reason(
    tmp_path: Path,
) -> None:
    route = respx.post(DEFAULT_SERVICE_URL).mock(return_value=_REDIRECT)
    setup = _Setup(tmp_path)

    result = setup.download(KEYS["autorizado_v110"])

    missing = result.not_downloaded
    assert missing is not None
    assert (missing.status, missing.reason, missing.attempts) == (
        KeyFinalStatus.MISSING,
        "RETRIES_EXHAUSTED",
        7,
    )
    assert route.call_count == 7
    assert setup.waits == [1, 2, 4, 8, 16, 32]


@respx.mock
def test_a_key_with_a_valid_xml_already_saved_makes_no_queries(tmp_path: Path) -> None:
    route = respx.post(DEFAULT_SERVICE_URL).mock(return_value=_ok("autorizado_factura_1.1.0.xml"))
    setup, key = _Setup(tmp_path), KEYS["autorizado_v110"]
    setup.download(key)
    calls_before = route.call_count

    again = setup.download(key)

    assert (again.downloaded, again.reused, again.attempts) == (True, True, 0)
    assert route.call_count == calls_before


@respx.mock
def test_a_corrupt_xml_already_saved_is_downloaded_again(tmp_path: Path) -> None:
    route = respx.post(DEFAULT_SERVICE_URL).mock(return_value=_ok("autorizado_factura_1.1.0.xml"))
    setup, key = _Setup(tmp_path), KEYS["autorizado_v110"]
    corrupt = setup.xml_file(key)
    corrupt.parent.mkdir(parents=True)
    corrupt.write_text("<autorizacion>", encoding="utf-8")

    result = setup.download(key)

    assert (result.downloaded, result.reused, route.call_count) == (True, False, 1)
    assert etree.parse(str(corrupt)).getroot().findtext("estado") == "AUTORIZADO"


@respx.mock
def test_a_domain_outside_the_allowlist_is_blocked_and_not_retried(tmp_path: Path) -> None:
    route = respx.post("https://otro.example.com/ws").mock(return_value=_ok("sin_resultados.xml"))
    setup = _Setup(tmp_path, service_url="https://otro.example.com/ws")

    with pytest.raises(OutboundUrlBlockedError):
        setup.download(KEYS["autorizado_v110"])

    assert not route.called
    assert setup.waits == []
