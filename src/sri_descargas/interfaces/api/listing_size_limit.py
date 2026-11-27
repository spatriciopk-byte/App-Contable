"""Middleware ASGI que rechaza con ``413`` el listado cuyo cuerpo supera el tamaño máximo.

Mira la cabecera ``Content-Length`` antes de que se lea el cuerpo, así un archivo demasiado grande
no se copia a disco. Solo actúa sobre ``POST /v1/downloads/from-listing`` y solo si la petición
trae la cabecera ``Authorization``: sin token, la ruta responde ``401``. El tamaño real del archivo
se vuelve a comprobar al leerlo, para los envíos sin ``Content-Length``.
"""

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send

from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.interfaces.api.errors import error_response

LISTING_PATH = "/v1/downloads/from-listing"
# Margen del cuerpo multipart (fronteras y campos del formulario) sobre el tamaño del archivo
ENVELOPE_MARGIN_BYTES = 64 * 1024


def too_large_message(max_bytes: int) -> str:
    """Mensaje del ``413``: indica el límite en bytes y nunca el tamaño recibido."""
    return f"El listado supera el tamaño máximo permitido ({max_bytes} bytes)."


class ListingSizeLimitMiddleware:
    """Responde ``LISTING_TOO_LARGE`` (413) cuando ``Content-Length`` excede el límite.

    Args:
        app: Aplicación ASGI envuelta.
        max_bytes: Tamaño máximo del archivo del listado, en bytes.
    """

    def __init__(self, app: ASGIApp, max_bytes: int) -> None:
        """Guarda la aplicación envuelta y el límite."""
        self._app = app
        self._max_bytes = max_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Deja pasar la petición salvo que anuncie un cuerpo mayor al permitido."""
        if scope["type"] == "http" and self._exceeds_limit(scope):
            response = error_response(
                ErrorCode.LISTING_TOO_LARGE, too_large_message(self._max_bytes)
            )
            await response(scope, receive, send)
            return
        await self._app(scope, receive, send)

    def _exceeds_limit(self, scope: Scope) -> bool:
        """Indica si es una subida de listado con token y un ``Content-Length`` excesivo."""
        if scope["method"] != "POST" or scope["path"] != LISTING_PATH:
            return False
        headers = Headers(scope=scope)
        if not headers.get("authorization", "").strip():
            return False
        length = headers.get("content-length", "")
        return length.isdigit() and int(length) > self._max_bytes + ENVELOPE_MARGIN_BYTES
