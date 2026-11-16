"""Configuración de arranque del servidor de la API: host fijo y puerto configurable.

El servidor escucha siempre en ``127.0.0.1`` (el host no se puede cambiar). El puerto se toma del
argumento ``--port`` o de la variable de entorno ``SRI_DESCARGAS_PORT``; el argumento prevalece.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass

# Dirección en la que escucha el servidor: solo el propio equipo (NFR-007 del SRS-001)
HOST = "127.0.0.1"
DEFAULT_PORT = 8765
PORT_ENV_VARIABLE = "SRI_DESCARGAS_PORT"
_MIN_PORT = 1
_MAX_PORT = 65535


class SettingsError(ValueError):
    """Configuración de arranque inválida; el mensaje está en español y se muestra al usuario."""


@dataclass(frozen=True)
class ServerSettings:
    """Configuración con la que arranca el servidor.

    Attributes:
        port: Puerto TCP en el que escucha el servidor.
    """

    port: int = DEFAULT_PORT

    @property
    def host(self) -> str:
        """Dirección de escucha; siempre el propio equipo (``127.0.0.1``)."""
        return HOST


def _parse_port(raw_value: str, origin: str) -> int:
    """Convierte un texto a puerto válido o lanza ``SettingsError`` nombrando su origen."""
    try:
        port = int(raw_value.strip())
    except ValueError:
        port = 0
    if not _MIN_PORT <= port <= _MAX_PORT:
        raise SettingsError(
            f"El puerto de {origin} debe ser un número entero entre {_MIN_PORT} y {_MAX_PORT}."
        )
    return port


def load_settings(
    cli_port: str | None = None, environ: Mapping[str, str] | None = None
) -> ServerSettings:
    """Resuelve la configuración del servidor.

    El argumento de línea de comandos prevalece sobre la variable de entorno, y esta sobre el valor
    por defecto.

    Args:
        cli_port: Valor del argumento ``--port``, o ``None`` si no se indicó.
        environ: Variables de entorno; por defecto, las del proceso.

    Returns:
        La configuración resuelta.

    Raises:
        SettingsError: Si el puerto indicado no es un entero entre 1 y 65535.
    """
    variables = os.environ if environ is None else environ
    if cli_port is not None:
        return ServerSettings(port=_parse_port(cli_port, "--port"))
    if PORT_ENV_VARIABLE in variables:
        return ServerSettings(port=_parse_port(variables[PORT_ENV_VARIABLE], PORT_ENV_VARIABLE))
    return ServerSettings()
