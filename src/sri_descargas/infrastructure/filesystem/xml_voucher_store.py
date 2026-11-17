"""Almacén de XML autorizados: ``<destino>/<identificación>/<AAAA-MM>/xml/<clave>.xml`` (ADR-008).

El mes lo indica la propia clave (BR-04). La escritura es atómica (archivo temporal y reemplazo)
para no dejar nunca un XML a medias, y un error de disco se informa como ``STORAGE_ERROR``. Un XML
que ya existe se revisa antes de reutilizarlo: debe ser la autorización ``AUTORIZADO`` de la clave.
"""

import contextlib
import os
import tempfile
from pathlib import Path

from lxml import etree

from sri_descargas.domain.access_key import issue_month
from sri_descargas.domain.authorization_errors import InvalidVoucherXmlError
from sri_descargas.domain.authorization_response import AuthorizationResponse
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.existing_xml_state_enum import ExistingXmlState
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.infrastructure.filesystem.output_layout import OutputLayout

_STORAGE_MESSAGE = "No se pudo guardar el XML del comprobante en la carpeta de destino."
_AUTHORIZED = "AUTORIZADO"


def _secure_parser() -> etree.XMLParser:
    """Parser que no resuelve entidades externas ni accede a la red."""
    return etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)


def _parse(text: str | bytes) -> etree._Element:
    """Parsea un XML con el parser seguro; ``etree.XMLSyntaxError`` si no está bien formado."""
    data = text.encode("utf-8") if isinstance(text, str) else text
    return etree.fromstring(data, parser=_secure_parser())


def _build_authorization(response: AuthorizationResponse, voucher: str) -> bytes:
    """Arma el XML de la autorización con el comprobante dentro, en un bloque CDATA."""
    root = etree.Element("autorizacion")
    fields = (
        ("estado", response.status),
        ("numeroAutorizacion", response.authorization_number),
        ("fechaAutorizacion", response.authorization_date),
        ("ambiente", response.environment),
    )
    for name, value in fields:
        if value is not None:
            etree.SubElement(root, name).text = value
    voucher_node = etree.SubElement(root, "comprobante")
    try:
        voucher_node.text = etree.CDATA(voucher)
    except ValueError:  # el comprobante trae ``]]>``: no cabe en un CDATA, se guarda escapado
        voucher_node.text = voucher
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8")


def _is_valid_authorization(content: bytes, access_key: str) -> bool:
    """Indica si el contenido es la autorización ``AUTORIZADO`` de esa clave con su comprobante."""
    try:
        root = _parse(content)
        voucher = _parse(root.findtext("comprobante") or "")
    except etree.XMLSyntaxError:
        return False
    return (
        root.tag == "autorizacion"
        and root.findtext("estado") == _AUTHORIZED
        and voucher.findtext("infoTributaria/claveAcceso") == access_key
    )


class XmlVoucherStore:
    """Implementa ``VoucherXmlStore`` sobre las carpetas de salida de cada cliente y mes."""

    def __init__(self, layout: OutputLayout) -> None:
        """Recibe la estructura de carpetas de salida."""
        self._layout = layout

    def save(self, identification: str, access_key: str, response: AuthorizationResponse) -> Path:
        """Guarda la autorización completa de forma atómica en la carpeta ``xml`` del mes."""
        voucher = response.voucher_xml
        if not voucher or not voucher.strip():
            raise InvalidVoucherXmlError("La autorización no trae el comprobante.")
        try:
            _parse(voucher)
        except etree.XMLSyntaxError as error:
            raise InvalidVoucherXmlError("El comprobante no es un XML bien formado.") from error
        month = issue_month(access_key)
        target = self._layout.xml_file(identification, month, access_key)
        content = _build_authorization(response, voucher)
        try:
            self._layout.create_month_directories(identification, month)
            self._write_atomically(target, content)
        except OSError as error:
            raise JobFailedError(ErrorCode.STORAGE_ERROR, _STORAGE_MESSAGE) from error
        return target

    def existing_state(self, identification: str, access_key: str) -> ExistingXmlState:
        """Revisa el XML que ya hubiera de la clave en la carpeta de su mes de emisión."""
        path = self._layout.xml_file(identification, issue_month(access_key), access_key)
        try:
            content = path.read_bytes()
        except FileNotFoundError:
            return ExistingXmlState.ABSENT
        except OSError:
            return ExistingXmlState.INVALID
        if _is_valid_authorization(content, access_key):
            return ExistingXmlState.VALID
        return ExistingXmlState.INVALID

    @staticmethod
    def _write_atomically(target: Path, content: bytes) -> None:
        """Escribe en un archivo temporal de la misma carpeta y lo reemplaza al terminar."""
        descriptor, temporary = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
        try:
            with os.fdopen(descriptor, "wb") as file:
                file.write(content)
            os.replace(temporary, target)
        except BaseException:
            with contextlib.suppress(OSError):
                os.unlink(temporary)
            raise
