"""Clientes httpx que comprueban cada petición, incluidas las redirecciones, con el guardián.

Todo adaptador que se conecte a internet debe crear su cliente con estas funciones: así ninguna
conexión sale hacia un dominio que no figure en ``[outbound] allowed_domains`` (ADR-011).
"""

import logging
from typing import Any

import httpx

from sri_descargas.domain.outbound_url_guard import OutboundUrlBlockedError, OutboundUrlGuard

_LOGGER = logging.getLogger(__name__)


def _check_request(guard: OutboundUrlGuard, request: httpx.Request) -> None:
    """Bloquea la petición si su dominio no está permitido y registra solo el dominio."""
    try:
        guard.check(str(request.url))
    except OutboundUrlBlockedError as error:
        _LOGGER.warning("Conexión saliente bloqueada: dominio %s no permitido.", error.domain)
        raise


def create_guarded_client(guard: OutboundUrlGuard, **options: Any) -> httpx.Client:
    """Crea un cliente httpx síncrono que aplica el guardián a cada petición.

    Args:
        guard: Guardián de URLs salientes.
        **options: Opciones adicionales de ``httpx.Client`` (tiempos de espera, redirecciones…).

    Returns:
        El cliente listo para usar.
    """

    def hook(request: httpx.Request) -> None:
        _check_request(guard, request)

    return httpx.Client(event_hooks={"request": [hook]}, **options)


def create_guarded_async_client(guard: OutboundUrlGuard, **options: Any) -> httpx.AsyncClient:
    """Crea un cliente httpx asíncrono que aplica el guardián a cada petición.

    Args:
        guard: Guardián de URLs salientes.
        **options: Opciones adicionales de ``httpx.AsyncClient``.

    Returns:
        El cliente listo para usar.
    """

    async def hook(request: httpx.Request) -> None:
        _check_request(guard, request)

    return httpx.AsyncClient(event_hooks={"request": [hook]}, **options)
