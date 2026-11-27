"""Lectura del listado ``.txt`` del portal: claves válidas, inválidas y duplicadas.

El listado llega separado por tabulaciones, en Latin-1, con un encabezado de 12 columnas. De cada
fila se toma la clave de acceso: la inválida (49 dígitos y módulo 11) se marca ``INVALID`` y la
válida se registra una sola vez con su tipo y su mes de emisión, el que indica la propia clave
(BR-04), sin importar en qué listado mensual apareció. Un listado vacío no es un error.
"""

from collections.abc import Sequence
from dataclasses import dataclass

from sri_descargas.domain.access_key import (
    ACCESS_KEY_LENGTH,
    is_valid_access_key,
    issue_month,
    voucher_type_code,
)
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_models import NotDownloadedKey

LISTING_ENCODING = "latin-1"
KEY_COLUMN = "CLAVE_ACCESO"
RECIPIENT_COLUMN = "IDENTIFICACION_RECEPTOR"
LISTING_COLUMNS = (
    "RUC_EMISOR",
    "RAZON_SOCIAL_EMISOR",
    "TIPO_COMPROBANTE",
    "SERIE_COMPROBANTE",
    KEY_COLUMN,
    "FECHA_AUTORIZACION",
    "FECHA_EMISION",
    RECIPIENT_COLUMN,
    "VALOR_SIN_IMPUESTOS",
    "IVA",
    "IMPORTE_TOTAL",
    "NUMERO_DOCUMENTO_MODIFICADO",
)
_SEPARATOR = "\t"
_INVALID_REASON = (
    f"Clave de acceso inválida: debe tener {ACCESS_KEY_LENGTH} dígitos y un dígito verificador "
    "correcto."
)


class ListingFormatError(ValueError):
    """El listado del portal no tiene el encabezado esperado; el formato del portal cambió."""


@dataclass(frozen=True)
class ListedKey:
    """Clave de acceso válida del listado, con su tipo y su mes de emisión.

    Attributes:
        access_key: Clave de acceso de 49 dígitos.
        voucher_type: Código del tipo de comprobante que indica la propia clave (``01``...).
        issue_month: Mes de emisión ``AAAA-MM`` que indica la propia clave.
    """

    access_key: str
    voucher_type: str
    issue_month: str


@dataclass(frozen=True)
class ParsedListing:
    """Resultado de leer un listado.

    Attributes:
        valid_keys: Claves válidas, cada una una sola vez y en el orden del listado.
        invalid_keys: Claves inválidas con estado ``INVALID``, cada una una sola vez.
        duplicates: Filas con una clave que ya había aparecido en el listado.
        row_count: Filas con clave, repetidas incluidas.
    """

    valid_keys: tuple[ListedKey, ...]
    invalid_keys: tuple[NotDownloadedKey, ...]
    duplicates: int
    row_count: int


def _invalid_key(access_key: str) -> NotDownloadedKey:
    """Crea el registro de una clave inválida, sin tipo ni fecha si no se pueden leer de ella."""
    well_formed = (
        len(access_key) == ACCESS_KEY_LENGTH and access_key.isascii() and access_key.isdigit()
    )
    return NotDownloadedKey(
        access_key=access_key,
        voucher_type=voucher_type_code(access_key) if well_formed else None,
        issue_date=None,
        status=KeyFinalStatus.INVALID,
        reason=_INVALID_REASON,
        sri_message=None,
        attempts=0,
    )


def _header_columns(header: str) -> list[str]:
    """Valida el encabezado de 12 columnas y devuelve sus nombres en orden.

    Raises:
        ListingFormatError: Si falta alguna de las columnas esperadas.
    """
    columns = [column.strip() for column in header.split(_SEPARATOR)]
    missing = [column for column in LISTING_COLUMNS if column not in columns]
    if missing:
        raise ListingFormatError(
            "El listado del portal no tiene las columnas esperadas; falta: "
            + ", ".join(missing)
            + "."
        )
    return columns


def _key_index(header: str) -> int:
    """Valida el encabezado y devuelve la posición de la clave de acceso."""
    return _header_columns(header).index(KEY_COLUMN)


def merge_listings(contents: Sequence[bytes]) -> bytes:
    """Une varios listados en uno solo, con un único encabezado y las filas de todos.

    Los listados vacíos se ignoran; si solo queda uno, se devuelve tal como llegó.

    Args:
        contents: Bytes de cada listado, en el orden en que se pidieron.

    Returns:
        El listado unido; vacío si ninguno trae contenido.

    Raises:
        ListingFormatError: Si los encabezados de los listados no coinciden.
    """
    present = [content for content in contents if content.strip()]
    if len(present) <= 1:
        return present[0] if present else b""
    first_lines = present[0].decode(LISTING_ENCODING).splitlines()
    header = first_lines[0]
    rows = [line for line in first_lines[1:] if line.strip()]
    for content in present[1:]:
        lines = content.decode(LISTING_ENCODING).splitlines()
        if lines[0].strip() != header.strip():
            raise ListingFormatError(
                "Los listados diarios del portal tienen encabezados distintos."
            )
        rows.extend(line for line in lines[1:] if line.strip())
    return "\n".join([header, *rows]).encode(LISTING_ENCODING)


def listing_recipients(content: bytes) -> tuple[str, ...]:
    """Devuelve las identificaciones de receptor de las filas con clave, cada una una sola vez.

    Una fila con clave y receptor vacío aporta la cadena vacía, para que quien la use pueda
    rechazarla. Las filas sin clave no cuentan.

    Args:
        content: Bytes del ``.txt`` tal como llegó; vacío si no trae nada.

    Returns:
        Los receptores en el orden en que aparecen; vacío si el listado no tiene filas con clave.

    Raises:
        ListingFormatError: Si el encabezado no trae las 12 columnas esperadas.
    """
    lines = [line for line in content.decode(LISTING_ENCODING).splitlines() if line.strip()]
    if not lines:
        return ()
    columns = _header_columns(lines[0])
    key_index, recipient_index = columns.index(KEY_COLUMN), columns.index(RECIPIENT_COLUMN)
    recipients: dict[str, None] = {}
    for line in lines[1:]:
        fields = line.split(_SEPARATOR)
        if key_index >= len(fields) or not fields[key_index].strip():
            continue
        recipient = fields[recipient_index].strip() if recipient_index < len(fields) else ""
        recipients[recipient] = None
    return tuple(recipients)


def parse_listing(content: bytes) -> ParsedListing:
    """Lee el listado del portal y clasifica sus claves.

    Args:
        content: Bytes del ``.txt`` tal como llegó; vacío si el portal no devolvió nada.

    Returns:
        Las claves válidas (una vez cada una), las inválidas y los conteos.

    Raises:
        ListingFormatError: Si el encabezado no trae las 12 columnas esperadas.
    """
    lines = [line for line in content.decode(LISTING_ENCODING).splitlines() if line.strip()]
    if not lines:
        return ParsedListing((), (), 0, 0)
    index = _key_index(lines[0])
    seen: set[str] = set()
    valid: list[ListedKey] = []
    invalid: list[NotDownloadedKey] = []
    duplicates = row_count = 0
    for line in lines[1:]:
        fields = line.split(_SEPARATOR)
        access_key = fields[index].strip() if index < len(fields) else ""
        if not access_key:
            continue
        row_count += 1
        if access_key in seen:
            duplicates += 1
            continue
        seen.add(access_key)
        if is_valid_access_key(access_key):
            valid.append(
                ListedKey(access_key, voucher_type_code(access_key), issue_month(access_key))
            )
        else:
            invalid.append(_invalid_key(access_key))
    return ParsedListing(tuple(valid), tuple(invalid), duplicates, row_count)
