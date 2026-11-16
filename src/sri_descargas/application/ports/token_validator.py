"""Puerto TokenValidator: contrato para validar el token Bearer de la aplicación consumidora.

Define el protocolo que implementa cada validador; los resultados posibles están en
``TokenValidationResult``. La implementación inicial acepta cualquier token no vacío; la validación
real (expiración, revocación, sesión y permisos) se registra después sin modificar los endpoints ni
los casos de uso.
"""

from typing import Protocol

from sri_descargas.application.enums.token_validation_result_enum import TokenValidationResult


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
