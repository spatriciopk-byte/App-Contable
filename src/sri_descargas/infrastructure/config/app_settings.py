"""Configuración de arranque del motor: host y puerto leídos del entorno y del archivo ``.env``.

Es el único módulo que contiene los valores por defecto. La precedencia es: argumento ``--port``,
variable de entorno del proceso, archivo ``.env`` de la carpeta de ejecución y valor por defecto.
"""

from pathlib import Path
from typing import Any

from pydantic import ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
ENV_PREFIX = "SRI_DESCARGAS_"
HOST_ENV_VARIABLE = f"{ENV_PREFIX}HOST"
PORT_ENV_VARIABLE = f"{ENV_PREFIX}PORT"
PORT_ARGUMENT = "--port"
# Hosts permitidos mientras no exista la lista blanca de hosts (WI-003): solo el propio equipo
LOCAL_HOSTS = frozenset({DEFAULT_HOST, "localhost", "::1"})
_MIN_PORT = 1
_MAX_PORT = 65535
_VALUE_ERROR_PREFIX = "Value error, "


class SettingsError(ValueError):
    """Configuración de arranque inválida; el mensaje está en español y se muestra al usuario."""


def _parse_port(raw_value: object, origin: str) -> int:
    """Convierte un valor a puerto válido o lanza ``ValueError`` nombrando su origen."""
    try:
        port = int(str(raw_value).strip())
    except ValueError:
        port = 0
    if not _MIN_PORT <= port <= _MAX_PORT:
        raise ValueError(
            f"El puerto de {origin} debe ser un número entero entre {_MIN_PORT} y {_MAX_PORT}."
        )
    return port


class AppSettings(BaseSettings):
    """Valores con los que arranca el motor.

    Attributes:
        host: Dirección en la que escucha el servidor.
        port: Puerto TCP en el que escucha el servidor.
    """

    model_config = SettingsConfigDict(
        env_prefix=ENV_PREFIX,
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
    )

    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT

    @field_validator("host", mode="before")
    @classmethod
    def _validate_host(cls, value: object) -> str:
        """Rechaza un host vacío o que no sea local."""
        host = str(value).strip()
        if not host:
            raise ValueError(f"{HOST_ENV_VARIABLE} no puede estar vacío.")
        if host not in LOCAL_HOSTS:
            allowed = ", ".join(sorted(LOCAL_HOSTS))
            raise ValueError(f"{HOST_ENV_VARIABLE} debe ser un host local ({allowed}).")
        return host

    @field_validator("port", mode="before")
    @classmethod
    def _validate_port(cls, value: object) -> int:
        """Rechaza un puerto no numérico o fuera del rango 1 a 65535."""
        return _parse_port(value, PORT_ENV_VARIABLE)


def _first_message(error: ValidationError) -> str:
    """Devuelve el primer mensaje de validación sin el prefijo técnico de pydantic."""
    message = str(error.errors()[0]["msg"])
    return message.removeprefix(_VALUE_ERROR_PREFIX)


def load_app_settings(
    cli_port: str | None = None, env_file: str | Path | None = None
) -> AppSettings:
    """Resuelve la configuración: argumento, entorno, ``.env`` y valor por defecto.

    Args:
        cli_port: Valor del argumento ``--port``, o ``None`` si no se indicó.
        env_file: Archivo ``.env`` a leer; por defecto, el de la carpeta de ejecución.

    Returns:
        La configuración resuelta.

    Raises:
        SettingsError: Si el host o el puerto son inválidos; el mensaje nombra la variable.
    """
    arguments: dict[str, Any] = {}
    if env_file is not None:
        arguments["_env_file"] = env_file
    try:
        if cli_port is not None:
            arguments["port"] = _parse_port(cli_port, PORT_ARGUMENT)
        return AppSettings(**arguments)
    except ValidationError as error:
        raise SettingsError(_first_message(error)) from error
    except ValueError as error:
        raise SettingsError(str(error)) from error
