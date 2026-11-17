"""Resultado de un trabajo ``COMPLETED``: con todas las claves resueltas o con faltantes."""

from enum import StrEnum


class JobOutcome(StrEnum):
    """Resultado de un trabajo completado (MD-002); solo existe con el estado ``COMPLETED``."""

    COMPLETED = "COMPLETED"
    COMPLETED_WITH_MISSING = "COMPLETED_WITH_MISSING"
