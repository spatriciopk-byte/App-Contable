"""Origen de un trabajo: descarga nueva o reintento de claves faltantes."""

from enum import StrEnum


class JobKind(StrEnum):
    """Tipo de trabajo (MD-002); un ``RETRY`` no usa el portal del SRI."""

    DOWNLOAD = "DOWNLOAD"
    RETRY = "RETRY"
