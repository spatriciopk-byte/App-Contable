"""Puerto AuthorizationService: consulta al SRI la autorización de una clave de acceso.

No usa el portal ni la clave del SRI: es la misma consulta pública para cualquier tipo de
comprobante (ADR-007).
"""

from typing import Protocol

from sri_descargas.domain.authorization_response import AuthorizationResponse, CountedAuthorization


class AuthorizationService(Protocol):
    """Consulta la autorización de un comprobante por su clave de acceso."""

    def authorize(self, access_key: str) -> AuthorizationResponse:
        """Pide al SRI la autorización de la clave.

        Args:
            access_key: Clave de acceso válida de 49 dígitos.

        Returns:
            La respuesta del SRI; con ``status`` ``None`` si no devolvió autorización.

        Raises:
            TransientAuthorizationError: Si el servicio falló de forma pasajera.
            AuthorizationServiceError: Si el servicio falló de forma definitiva.
            OutboundUrlBlockedError: Si el dominio del servicio no está en la lista blanca.
        """
        ...


class CountedAuthorizationService(Protocol):
    """Consulta con reintentos que informa cuántos intentos hicieron falta."""

    def authorize_counted(self, access_key: str) -> CountedAuthorization:
        """Pide al SRI la autorización de la clave, reintentando los fallos transitorios.

        Raises:
            RetriesExhaustedError: Si se agotaron los reintentos.
            AuthorizationServiceError: Si el servicio falló de forma definitiva.
            OutboundUrlBlockedError: Si el dominio del servicio no está en la lista blanca.
        """
        ...
