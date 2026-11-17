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


class RetriesExhaustedError(Exception):
    """Se agotaron los reintentos de una consulta: la clave queda ``FALTANTE`` (``RED_AGOTADA``).

    Attributes:
        attempts: Intentos hechos, el primero incluido.
        reason: Motivo breve del último fallo, en español.
    """

    def __init__(self, attempts: int, reason: str) -> None:
        """Crea el error con el número de intentos y el motivo del último fallo."""
        super().__init__(f"Se agotaron los reintentos tras {attempts} intentos: {reason}")
        self.attempts = attempts
        self.reason = reason


class InvalidVoucherXmlError(ValueError):
    """El comprobante de la autorización falta o no es un XML bien formado.

    La clave pasa a ``FALTANTE`` con motivo ``XML_INVALIDO``.
    """
