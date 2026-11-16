"""Middleware ASGI que rechaza las peticiones cuya cabecera ``Host`` no está en la lista blanca."""

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send

from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.interfaces.api.errors import error_response


class AllowedHostsMiddleware:
    """Responde ``HOST_NOT_ALLOWED`` (400) con el formato único de error a un ``Host`` no listado.

    Args:
        app: Aplicación ASGI envuelta.
        allowlist: Lista blanca con los hosts permitidos.
    """

    def __init__(self, app: ASGIApp, allowlist: Allowlist) -> None:
        """Guarda la aplicación envuelta y la lista blanca."""
        self._app = app
        self._allowlist = allowlist

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Deja pasar la petición si su ``Host`` está permitido; si no, responde el error."""
        if scope["type"] not in ("http", "websocket"):
            await self._app(scope, receive, send)
            return
        host = Headers(scope=scope).get("host", "")
        if self._allowlist.is_host_allowed(host):
            await self._app(scope, receive, send)
            return
        # El mensaje no repite el valor recibido (estándar api/sin-secretos-en-logs)
        response = error_response(ErrorCode.HOST_NOT_ALLOWED)
        await response(scope, receive, send)
