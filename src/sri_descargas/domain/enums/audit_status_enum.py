"""Estado de un evento de la bitácora; el valor es la etiqueta en español del log."""

from enum import StrEnum


class AuditStatus(StrEnum):
    """Estado de un evento de la bitácora (observability/eventos-bitacora)."""

    START = "INICIO"
    OK = "OK"
    ERROR = "ERROR"
    CAPTCHA = "CAPTCHA"
    END = "FIN"
