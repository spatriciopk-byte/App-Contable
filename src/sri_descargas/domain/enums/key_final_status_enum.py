"""Estados finales de una clave que no quedó descargada (MD-005)."""

from enum import StrEnum


class KeyFinalStatus(StrEnum):
    """Estado de una clave en ``summary.not_downloaded``."""

    NOT_AUTHORIZED = "NOT_AUTHORIZED"
    MISSING = "MISSING"
    INVALID = "INVALID"
