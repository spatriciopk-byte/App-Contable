"""Excepciones del dominio del trabajo de descarga: transición inválida y fallo de ejecución."""

from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.job_models import JobSummary


class InvalidJobTransitionError(ValueError):
    """Se intentó una transición que el diagrama de estados del trabajo no permite."""


class JobFailedError(Exception):
    """Fallo de ejecución que un ejecutor informa al caso de uso; el trabajo pasa a ``FAILED``.

    Attributes:
        code: Código de ejecución del catálogo de errores.
        message: Mensaje en español para mostrar al contador, sin la clave del SRI.
        summary: Resumen de lo procesado hasta el fallo, si el ejecutor lo conoce; el trabajo
            ``FAILED`` lo conserva.
    """

    def __init__(self, code: ErrorCode, message: str, summary: JobSummary | None = None) -> None:
        """Crea el fallo con su código, su mensaje y, si lo hay, lo procesado hasta entonces."""
        super().__init__(message)
        self.code = code
        self.message = message
        self.summary = summary


class CaptchaRejectedError(JobFailedError):
    """El portal respondió «Captcha incorrecta»: puede reintentarse con una sesión nueva."""


class InvalidListingFileError(ValueError):
    """El listado subido no sirve (formato, sin claves o receptores); la interfaz lo hace ``422``.

    El mensaje explica el motivo sin repetir el contenido del archivo ni las identificaciones.
    """


class ListingIdentificationMismatchError(ValueError):
    """La identificación enviada no coincide con la del receptor del listado (``422``).

    El mensaje trae la identificación del receptor parcialmente oculta.
    """


class InvalidDownloadRequestError(ValueError):
    """La solicitud de descarga no cumple las reglas; la interfaz la traduce a ``422``.

    Attributes:
        reasons: Todas las razones del rechazo, en español, sin la clave ni la identificación.
    """

    def __init__(self, reasons: tuple[str, ...]) -> None:
        """Crea el error con la lista de razones."""
        super().__init__(" ".join(reasons))
        self.reasons = reasons
