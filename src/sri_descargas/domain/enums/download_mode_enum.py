"""Modos de descarga que el trabajo entrega al puerto de ejecución (MD-001)."""

from enum import StrEnum


class DownloadMode(StrEnum):
    """Qué claves consulta el trabajo en el web service; ``PENDING`` es el valor por defecto."""

    PENDING = "PENDING"
    FAILED_ONLY = "FAILED_ONLY"
    ALL = "ALL"
