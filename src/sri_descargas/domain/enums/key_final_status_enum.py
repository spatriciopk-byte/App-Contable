"""Estados finales de una clave de acceso de un cliente (MD-005)."""

from enum import StrEnum


class KeyFinalStatus(StrEnum):
    """Estado final de una clave.

    ``DOWNLOADED`` es el estado de una clave con su XML guardado; los demás son los que aparecen en
    ``summary.not_downloaded`` y nunca llevan ``DOWNLOADED``.
    """

    DOWNLOADED = "DOWNLOADED"
    NOT_AUTHORIZED = "NOT_AUTHORIZED"
    MISSING = "MISSING"
    INVALID = "INVALID"
