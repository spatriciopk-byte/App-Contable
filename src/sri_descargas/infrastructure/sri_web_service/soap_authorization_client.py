"""Cliente SOAP propio (httpx + lxml) del web service de autorización del SRI (ADR-004).

Envía la clave de acceso y lee la autorización completa sin iniciar sesión en el portal. Nunca sigue
redirecciones (el SRI responde a veces con una 302 hacia una IP): las trata como fallo transitorio.
Todas las conexiones pasan por el cliente protegido por la lista blanca de dominios (ADR-011).
"""

from typing import Any, cast

import httpx
from lxml import etree

from sri_descargas.domain.authorization_errors import (
    AuthorizationServiceError,
    TransientAuthorizationError,
)
from sri_descargas.domain.authorization_response import AuthorizationResponse
from sri_descargas.domain.job_models import SriMessage
from sri_descargas.domain.outbound_url_guard import OutboundUrlGuard
from sri_descargas.infrastructure.http.guarded_http_client import create_guarded_client

# Único lugar de configuración de la URL del servicio (se puede cambiar al crear el cliente)
DEFAULT_SERVICE_URL = (
    "https://cel.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline"
)
DEFAULT_TIMEOUT_SECONDS = 30.0
_SOAP_NAMESPACE = "http://schemas.xmlsoap.org/soap/envelope/"
_SERVICE_NAMESPACE = "http://ec.gob.sri.ws.autorizacion"
_HTTP_OK = 200
_HTTP_SERVER_ERROR = 500
_HTTP_TOO_MANY_REQUESTS = 429
_HTTP_REDIRECT_MIN = 300
_HTTP_REDIRECT_MAX = 399
_STATUS_AUTHORIZED = "AUTORIZADO"


def _secure_parser() -> etree.XMLParser:
    """Parser que no resuelve entidades externas ni accede a la red (respuesta no confiable)."""
    return etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)


def build_envelope(access_key: str) -> bytes:
    """Arma el sobre SOAP que pide la autorización de una clave de acceso."""
    envelope = etree.Element(f"{{{_SOAP_NAMESPACE}}}Envelope", nsmap={"soapenv": _SOAP_NAMESPACE})
    etree.SubElement(envelope, f"{{{_SOAP_NAMESPACE}}}Header")
    body = etree.SubElement(envelope, f"{{{_SOAP_NAMESPACE}}}Body")
    request = etree.SubElement(
        body, f"{{{_SERVICE_NAMESPACE}}}autorizacionComprobante", nsmap={"ec": _SERVICE_NAMESPACE}
    )
    key = etree.SubElement(request, "claveAccesoComprobante")
    key.text = access_key
    return etree.tostring(envelope, xml_declaration=True, encoding="UTF-8")


def _child_text(element: Any, name: str) -> str | None:
    """Texto del primer hijo directo con ese nombre local, o ``None`` si falta o está vacío."""
    found = element.xpath(f"./*[local-name()='{name}']")
    if not found or found[0].text is None:
        return None
    text = str(found[0].text).strip()
    return text or None


def _read_messages(authorization: Any) -> tuple[SriMessage, ...]:
    """Lee los mensajes del SRI: identificador, texto e información adicional."""
    return tuple(
        SriMessage(
            identifier=_child_text(node, "identificador") or "",
            message=_child_text(node, "mensaje") or "",
            additional_info=_child_text(node, "informacionAdicional"),
        )
        for node in authorization.xpath(".//*[local-name()='mensajes']/*[local-name()='mensaje']")
    )


def _pick_authorization(authorizations: list[Any]) -> Any:
    """Elige la autorización ``AUTORIZADO`` si hay varias; si no, la primera."""
    for authorization in authorizations:
        if _child_text(authorization, "estado") == _STATUS_AUTHORIZED:
            return authorization
    return authorizations[0]


def parse_response(content: bytes) -> AuthorizationResponse:
    """Lee la respuesta SOAP del web service.

    Raises:
        TransientAuthorizationError: Si el cuerpo no es XML o no trae la respuesta esperada.
        AuthorizationServiceError: Si el servicio respondió con un ``Fault`` de SOAP.
    """
    try:
        root = etree.fromstring(content, parser=_secure_parser())
    except etree.XMLSyntaxError as error:
        raise TransientAuthorizationError("La respuesta del SRI no se pudo leer.") from error
    faults = cast("list[Any]", root.xpath("//*[local-name()='Fault']"))
    if faults:
        detail = _child_text(faults[0], "faultstring") or "sin detalle"
        raise AuthorizationServiceError(f"El servicio del SRI respondió con un error: {detail}.")
    if not root.xpath("//*[local-name()='RespuestaAutorizacionComprobante']"):
        raise TransientAuthorizationError("La respuesta del SRI no tiene el formato esperado.")
    authorizations = cast(
        "list[Any]",
        root.xpath("//*[local-name()='autorizaciones']/*[local-name()='autorizacion']"),
    )
    if not authorizations:
        return AuthorizationResponse(None, None, None, None, None, ())
    authorization = _pick_authorization(authorizations)
    return AuthorizationResponse(
        status=_child_text(authorization, "estado"),
        authorization_number=_child_text(authorization, "numeroAutorizacion"),
        authorization_date=_child_text(authorization, "fechaAutorizacion"),
        environment=_child_text(authorization, "ambiente"),
        voucher_xml=_child_text(authorization, "comprobante"),
        messages=_read_messages(authorization),
    )


class SoapAuthorizationClient:
    """Implementa ``AuthorizationService`` con una petición SOAP por clave."""

    def __init__(self, http: httpx.Client, service_url: str = DEFAULT_SERVICE_URL) -> None:
        """Recibe el cliente HTTP (protegido por la lista blanca) y la URL del servicio."""
        self._http = http
        self._service_url = service_url

    def authorize(self, access_key: str) -> AuthorizationResponse:
        """Consulta el web service y devuelve la autorización de la clave."""
        try:
            response = self._http.post(
                self._service_url,
                content=build_envelope(access_key),
                headers={"Content-Type": "text/xml; charset=utf-8", "SOAPAction": '""'},
            )
        except httpx.TransportError as error:
            raise TransientAuthorizationError(
                "No se pudo conectar con el web service del SRI."
            ) from error
        status = response.status_code
        if (
            _HTTP_REDIRECT_MIN <= status <= _HTTP_REDIRECT_MAX
            or status >= _HTTP_SERVER_ERROR
            or status == _HTTP_TOO_MANY_REQUESTS
        ):
            raise TransientAuthorizationError(f"El web service del SRI respondió HTTP {status}.")
        if status != _HTTP_OK:
            raise AuthorizationServiceError(f"El web service del SRI respondió HTTP {status}.")
        return parse_response(response.content)


def create_authorization_client(
    guard: OutboundUrlGuard,
    service_url: str = DEFAULT_SERVICE_URL,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    **options: Any,
) -> SoapAuthorizationClient:
    """Crea el cliente con una conexión HTTP protegida por la lista blanca y sin redirecciones.

    Args:
        guard: Guardián de URLs salientes.
        service_url: URL del web service; por defecto la del SRI.
        timeout: Tiempo máximo de espera de cada consulta, en segundos.
        **options: Opciones adicionales de ``httpx.Client``.

    Returns:
        El cliente listo para consultar autorizaciones.
    """
    http = create_guarded_client(guard, follow_redirects=False, timeout=timeout, **options)
    return SoapAuthorizationClient(http, service_url)
