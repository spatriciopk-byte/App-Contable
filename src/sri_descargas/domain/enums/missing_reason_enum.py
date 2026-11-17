"""Motivos por los que una clave queda ``MISSING`` (``FALTANTE``); códigos de MD-005 en inglés."""

from enum import StrEnum


class MissingReason(StrEnum):
    """Motivo de una clave en estado ``MISSING`` (``FALTANTE``), tal como lo muestra la API.

    El Excel y la bitácora usan los nombres del SRS-001 (``NO_ENCONTRADO``, ``RED_AGOTADA``,
    ``FUERA_DE_RANGO``, ``XML_INVALIDO``).
    """

    NOT_FOUND = "NOT_FOUND"
    NETWORK_EXHAUSTED = "RETRIES_EXHAUSTED"
    OUT_OF_RANGE = "DATE_OUT_OF_RANGE"
    INVALID_XML = "INVALID_XML"
