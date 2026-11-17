"""Respuesta del web service de autorización del SRI para una clave de acceso."""

from dataclasses import dataclass

from sri_descargas.domain.job_models import SriMessage


@dataclass(frozen=True)
class AuthorizationResponse:
    """Autorización que devolvió el SRI, con el comprobante dentro y sus mensajes.

    Attributes:
        status: Estado de la autorización (``AUTORIZADO``, ``NO AUTORIZADO``, ``RECHAZADA``...);
            ``None`` si el SRI no devolvió ninguna autorización para la clave.
        authorization_number: Número de autorización, si lo hay.
        authorization_date: Fecha de autorización tal como la informa el SRI, si la hay.
        environment: Ambiente que informa el SRI (``PRODUCCIÓN`` o ``PRUEBAS``), si lo hay.
        voucher_xml: XML del comprobante que viene dentro de la autorización, si lo hay.
        messages: Mensajes del SRI (identificador, mensaje e información adicional).
    """

    status: str | None
    authorization_number: str | None
    authorization_date: str | None
    environment: str | None
    voucher_xml: str | None
    messages: tuple[SriMessage, ...]


@dataclass(frozen=True)
class CountedAuthorization:
    """Respuesta del SRI junto con los intentos que hicieron falta para obtenerla.

    Attributes:
        response: Autorización que devolvió el SRI.
        attempts: Intentos hechos, el primero incluido.
    """

    response: AuthorizationResponse
    attempts: int
