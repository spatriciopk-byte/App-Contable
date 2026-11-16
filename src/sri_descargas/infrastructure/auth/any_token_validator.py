"""Validador inicial de tokens: acepta cualquier token que no esté vacío."""

from sri_descargas.application.enums.token_validation_result_enum import TokenValidationResult


class AnyTokenValidator:
    """Implementación inicial de ``TokenValidator`` mientras no exista la validación real."""

    def validate(self, token: str) -> TokenValidationResult:
        """Valida un token aceptando cualquier cadena que no esté vacía.

        Args:
            token: Token recibido; no se registra ni se imprime.

        Returns:
            ``VALID`` si el token tiene algún carácter que no sea espacio, ``INVALID`` si no.
        """
        if token.strip():
            return TokenValidationResult.VALID
        return TokenValidationResult.INVALID
