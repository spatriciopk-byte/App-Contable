"""Motivos por los que una clave queda ``FALTANTE``; el valor es el código del SRS-001."""

from enum import StrEnum


class MissingReason(StrEnum):
    """Motivo de una clave en estado ``FALTANTE`` (sección 1.3 del SRS-001)."""

    NOT_FOUND = "NO_ENCONTRADO"
    NETWORK_EXHAUSTED = "RED_AGOTADA"
    OUT_OF_RANGE = "FUERA_DE_RANGO"
    INVALID_XML = "XML_INVALIDO"
