"""Origen de un trabajo: descarga nueva, reintento de claves faltantes o listado subido."""

from enum import StrEnum


class JobKind(StrEnum):
    """Tipo de trabajo (MD-002); ``RETRY`` y ``LISTING`` no usan el portal del SRI."""

    DOWNLOAD = "DOWNLOAD"
    RETRY = "RETRY"
    LISTING = "LISTING"
