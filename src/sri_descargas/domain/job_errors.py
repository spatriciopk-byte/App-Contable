"""Excepciones del dominio del trabajo de descarga: transición inválida y fallo de ejecución."""

from sri_descargas.domain.enums.error_code_enum import ErrorCode


class InvalidJobTransitionError(ValueError):
    """Se intentó una transición que el diagrama de estados del trabajo no permite."""


class JobFailedError(Exception):
    """Fallo de ejecución que un ejecutor informa al caso de uso; el trabajo pasa a ``FAILED``.

    Attributes:
        code: Código de ejecución del catálogo de errores.
        message: Mensaje en español para mostrar al contador, sin la clave del SRI.
    """

    def __init__(self, code: ErrorCode, message: str) -> None:
        """Crea el fallo con su código y su mensaje."""
        super().__init__(message)
        self.code = code
        self.message = message
