"""Arranque del servidor de la API con uvicorn, con el host y el puerto de la configuración."""

import logging
import socket

import uvicorn

from sri_descargas.application.ports.token_validator import TokenValidator
from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.infrastructure.config.app_settings import (
    PORT_ARGUMENT,
    PORT_ENV_VARIABLE,
    AppSettings,
)
from sri_descargas.interfaces.api.app import create_app

_LOGGER = logging.getLogger(__name__)


class ServerStartError(RuntimeError):
    """El servidor no pudo arrancar; el mensaje está en español y se muestra al usuario."""


def ensure_port_available(host: str, port: int) -> None:
    """Comprueba que el puerto esté libre antes de arrancar.

    Args:
        host: Dirección en la que se intentará escuchar.
        port: Puerto TCP a comprobar.

    Raises:
        ServerStartError: Si el puerto ya está en uso.
    """
    family = socket.AF_INET6 if ":" in host else socket.AF_INET
    with socket.socket(family, socket.SOCK_STREAM) as candidate:
        try:
            candidate.bind((host, port))
        except OSError as error:
            raise ServerStartError(
                f"El puerto {port} ya está en uso en {host}. "
                "Cierre el programa que lo usa o elija otro con "
                f"{PORT_ARGUMENT} o {PORT_ENV_VARIABLE}."
            ) from error


def run_server(
    settings: AppSettings,
    allowlist: Allowlist,
    token_validator: TokenValidator | None = None,
) -> None:
    """Arranca el servidor y bloquea hasta que se detenga.

    Args:
        settings: Configuración de arranque (host y puerto).
        allowlist: Lista blanca de orígenes CORS y hosts permitidos.
        token_validator: Validador de tokens opcional; por defecto el inicial.

    Raises:
        ServerStartError: Si el puerto está ocupado.
    """
    ensure_port_available(settings.host, settings.port)
    app = create_app(token_validator, settings, allowlist)
    _LOGGER.info("Servidor iniciado en http://%s:%s", settings.host, settings.port)
    uvicorn.run(app, host=settings.host, port=settings.port)
