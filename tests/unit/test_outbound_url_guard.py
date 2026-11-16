"""Pruebas unitarias del guardián de URLs salientes: dominios exactos y mensajes sin datos."""

import pytest

from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.domain.outbound_url_guard import OutboundUrlBlockedError, OutboundUrlGuard

WS_URL = "https://cel.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline"


def _guard(*domains: str) -> OutboundUrlGuard:
    return OutboundUrlGuard(Allowlist(allowed_domains=domains))


@pytest.mark.tc("WI-003/TC-005")
@pytest.mark.parametrize(
    "url", [WS_URL, "https://srienlinea.sri.gob.ec/", "http://CEL.sri.gob.ec:8443/x"]
)
def test_url_de_un_dominio_listado_se_permite(url: str) -> None:
    _guard("cel.sri.gob.ec", "srienlinea.sri.gob.ec").check(url)


@pytest.mark.tc("WI-003/TC-006")
def test_url_de_un_dominio_no_listado_se_bloquea_con_mensaje_en_espanol() -> None:
    with pytest.raises(OutboundUrlBlockedError, match="otro.example.com no figura en") as error:
        _guard("cel.sri.gob.ec").check("https://otro.example.com/datos")

    assert error.value.domain == "otro.example.com"
    assert "[outbound] allowed_domains" in str(error.value)


@pytest.mark.tc("WI-003/TC-007")
@pytest.mark.parametrize(
    "url",
    [
        "https://evilsri.gob.ec/",
        "https://cel.sri.gob.ec/",
        "https://cel.sri.gob.ec.evil.example.com/",
        "https://sri.gob.ec.otro.org/",
    ],
)
def test_sufijo_parecido_o_subdominio_no_listado_se_bloquea(url: str) -> None:
    with pytest.raises(OutboundUrlBlockedError):
        _guard("sri.gob.ec").check(url)


@pytest.mark.tc("WI-003/TC-007")
def test_el_subdominio_solo_pasa_si_se_lista_explicitamente() -> None:
    _guard("cel.sri.gob.ec").check("https://cel.sri.gob.ec/")


@pytest.mark.tc("WI-003/TC-006")
@pytest.mark.parametrize("url", ["", "/ruta/relativa", "file:///datos"])
def test_url_sin_dominio_se_bloquea(url: str) -> None:
    with pytest.raises(OutboundUrlBlockedError, match="sin dominio"):
        _guard("cel.sri.gob.ec").check(url)


@pytest.mark.tc("WI-003/TC-009")
def test_el_error_nombra_solo_el_dominio_sin_credenciales_ni_parametros() -> None:
    credentials = ("usuario", "clave")
    url = "https://" + ":".join(credentials) + "@otro.example.com/ruta?token=abc123"

    with pytest.raises(OutboundUrlBlockedError) as error:
        _guard("cel.sri.gob.ec").check(url)

    message = str(error.value)
    assert "otro.example.com" in message
    for sensitive in (*credentials, "token", "abc123"):
        assert sensitive not in message
