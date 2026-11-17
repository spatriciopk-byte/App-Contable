"""Errores de la consulta de autorización: fallos transitorios (se reintentan) y definitivos."""


class TransientAuthorizationError(Exception):
    """Fallo pasajero del servicio (tiempo agotado, redirección, 5xx, 429 o respuesta ilegible).

    Attributes:
        reason: Motivo breve en español, sin datos del cliente.
    """

    def __init__(self, reason: str) -> None:
        """Crea el error con su motivo."""
        super().__init__(reason)
        self.reason = reason


class AuthorizationServiceError(Exception):
    """Fallo definitivo del servicio: reintentar no lo arregla.

    Attributes:
        reason: Motivo breve en español, sin datos del cliente.
    """

    def __init__(self, reason: str) -> None:
        """Crea el error con su motivo."""
        super().__init__(reason)
        self.reason = reason
