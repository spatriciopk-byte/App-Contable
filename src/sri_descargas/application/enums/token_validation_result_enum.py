"""Resultados posibles de validar un token Bearer; cada valor se traduce a un código de error."""

from enum import StrEnum


class TokenValidationResult(StrEnum):
    """Resultado de validar un token; cada valor corresponde a un código del catálogo de errores."""

    VALID = "VALID"
    INVALID = "INVALID"
    EXPIRED = "EXPIRED"
    REVOKED = "REVOKED"
    SESSION_INVALID = "SESSION_INVALID"
    SESSION_EXPIRED = "SESSION_EXPIRED"
    INSUFFICIENT_PERMISSIONS = "INSUFFICIENT_PERMISSIONS"

    @property
    def is_valid(self) -> bool:
        """Indica si el resultado autoriza la petición (solo ``VALID``)."""
        return self is TokenValidationResult.VALID
