"""Apoyo de pruebas: arma listados ``.txt`` del portal ficticios (tabuladores, Latin-1)."""

from collections.abc import Sequence

COLUMNS = (
    "RUC_EMISOR",
    "RAZON_SOCIAL_EMISOR",
    "TIPO_COMPROBANTE",
    "SERIE_COMPROBANTE",
    "CLAVE_ACCESO",
    "FECHA_AUTORIZACION",
    "FECHA_EMISION",
    "IDENTIFICACION_RECEPTOR",
    "VALOR_SIN_IMPUESTOS",
    "IVA",
    "IMPORTE_TOTAL",
    "NUMERO_DOCUMENTO_MODIFICADO",
)


def build_row(
    access_key: str, issuer_name: str = "COMERCIAL EJEMPLO S.A.", recipient: str = "0999999999"
) -> str:
    """Arma una fila ficticia de 12 columnas con la clave de acceso y el receptor indicados."""
    values = (
        "9999999999001",
        issuer_name,
        "Factura",
        "001-001-000000001",
        access_key,
        "2026-10-15 10:00:00",
        "15/10/2026",
        recipient,
        "10.00",
        "1.20",
        "11.20",
        "",
    )
    return "\t".join(values)


def build_listing(rows: Sequence[str], columns: Sequence[str] = COLUMNS, eol: str = "\n") -> bytes:
    """Une encabezado y filas en un listado codificado en Latin-1, como lo entrega el portal."""
    return eol.join(["\t".join(columns), *rows]).encode("latin-1")
