"""Catálogo de códigos de error de la API del motor de descargas.

Los códigos se escriben en inglés y son el contrato estable con las aplicaciones consumidoras; el
mensaje legible en español, el estado HTTP y el formato de respuesta se resuelven en la capa de
interfaces.
"""

from enum import StrEnum


class ErrorCode(StrEnum):
    """Códigos de error de la sección 8.1 del SRS-001, agrupados por origen."""

    # Token y sesión de la aplicación consumidora
    TOKEN_MISSING = "TOKEN_MISSING"
    TOKEN_INVALID = "TOKEN_INVALID"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    TOKEN_REVOKED = "TOKEN_REVOKED"
    SESSION_INVALID = "SESSION_INVALID"
    SESSION_EXPIRED = "SESSION_EXPIRED"
    INSUFFICIENT_PERMISSIONS = "INSUFFICIENT_PERMISSIONS"

    # Errores de la petición HTTP
    INVALID_PARAMETERS = "INVALID_PARAMETERS"
    HOST_NOT_ALLOWED = "HOST_NOT_ALLOWED"
    ROUTE_NOT_FOUND = "ROUTE_NOT_FOUND"
    METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED"
    INTERNAL_ERROR = "INTERNAL_ERROR"

    # Errores de trabajos de descarga
    JOB_IN_PROGRESS = "JOB_IN_PROGRESS"
    JOB_NOT_FOUND = "JOB_NOT_FOUND"
    JOB_ALREADY_FINISHED = "JOB_ALREADY_FINISHED"
    JOB_NOT_RETRYABLE = "JOB_NOT_RETRYABLE"

    # Errores del listado subido (US-015)
    INVALID_LISTING_FILE = "INVALID_LISTING_FILE"
    LISTING_IDENTIFICATION_MISMATCH = "LISTING_IDENTIFICATION_MISMATCH"
    LISTING_TOO_LARGE = "LISTING_TOO_LARGE"

    # Errores de ejecución: se informan en el campo ``error`` de un trabajo ``FAILED``
    SRI_CREDENTIALS_REJECTED = "SRI_CREDENTIALS_REJECTED"
    SRI_UNAVAILABLE = "SRI_UNAVAILABLE"
    CAPTCHA_TIMEOUT = "CAPTCHA_TIMEOUT"
    STORAGE_ERROR = "STORAGE_ERROR"
