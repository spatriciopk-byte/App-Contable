"""Puerto TokenValidator: contrato para validar el token Bearer de la aplicación consumidora.

Define los resultados posibles de la validación y el protocolo que implementa cada validador. La
implementación inicial acepta cualquier token no vacío; la validación real (expiración, revocación,
sesión y permisos) se registra después sin modificar los endpoints ni los casos de uso.
"""

from enum import StrEnum
from typing import Protocol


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


class TokenValidator(Protocol):
    """Valida el token Bearer recibido en la cabecera ``Authorization``."""

    def validate(self, token: str) -> TokenValidationResult:
        """Valida un token.

        Args:
            token: Token tal como llegó después del esquema ``Bearer``; nunca se registra en logs.

        Returns:
            El resultado de la validación.
        """
        ...
