"""Configuración de arranque del motor: host, puerto y lista blanca, del entorno y de ``.env``.

Ningún valor de despliegue está escrito en el código: host, puerto y archivo de lista blanca se
definen en ``.env.<ambiente>`` (``.env.dev``, ``.env.qa`` o ``.env.prod``). El ambiente se elige con
la variable ``SRI_DESCARGAS_ENV``, definida en el entorno del proceso o en el archivo
``ambiente.env``; no hay ambiente por defecto. La precedencia es: argumento ``--port``, variable
de entorno del proceso, ``.env`` local y ``.env.<ambiente>``.
"""

from collections.abc import Sequence
from pathlib import Path
from typing import Any

from pydantic import ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_PREFIX = "SRI_DESCARGAS_"
ENVIRONMENT_VARIABLE = f"{ENV_PREFIX}ENV"
HOST_ENV_VARIABLE = f"{ENV_PREFIX}HOST"
PORT_ENV_VARIABLE = f"{ENV_PREFIX}PORT"
ALLOWLIST_ENV_VARIABLE = f"{ENV_PREFIX}ALLOWLIST_FILE"
PORT_ARGUMENT = "--port"
# Los nombres de ambiente son parte del contrato; sus valores viven en los archivos .env.<ambiente>
ENVIRONMENTS = ("dev", "qa", "prod")
LOCAL_ENV_FILE = ".env"
ENVIRONMENT_FILE = "ambiente.env"
_MIN_PORT = 1
_MAX_PORT = 65535
_VALUE_ERROR_PREFIX = "Value error, "


class SettingsError(ValueError):
    """Configuración de arranque inválida; el mensaje está en español y se muestra al usuario."""


def environment_file_name(environment: str) -> str:
    """Devuelve el nombre del archivo de un ambiente, por ejemplo ``.env.dev``."""
    return f"{LOCAL_ENV_FILE}.{environment}"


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
    """Valores con los que arranca el motor; todos son obligatorios y no tienen valor por defecto.

    Attributes:
        host: Dirección en la que escucha el servidor; debe figurar en ``[inbound] allowed_hosts``.
        port: Puerto TCP en el que escucha el servidor.
        allowlist_file: Archivo TOML con la lista blanca de orígenes, hosts y dominios.
    """

    model_config = SettingsConfigDict(
        env_prefix=ENV_PREFIX,
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
    )

    host: str
    port: int
    allowlist_file: Path

    @field_validator("host", mode="before")
    @classmethod
    def _validate_host(cls, value: object) -> str:
        """Rechaza un host vacío; que figure en la lista blanca lo comprueba el arranque."""
        host = str(value).strip()
        if not host:
            raise ValueError(f"{HOST_ENV_VARIABLE} no puede estar vacío.")
        return host

    @field_validator("port", mode="before")
    @classmethod
    def _validate_port(cls, value: object) -> int:
        """Rechaza un puerto no numérico o fuera del rango 1 a 65535."""
        return _parse_port(value, PORT_ENV_VARIABLE)


def _first_message(error: ValidationError, environment_file: str) -> str:
    """Devuelve el primer mensaje de validación en español, nombrando la variable que falta."""
    first = error.errors()[0]
    if first["type"] == "missing":
        variable = f"{ENV_PREFIX}{first['loc'][0]}".upper()
        return f"Falta la variable {variable}. Defínala en {environment_file} o en el entorno."
    return str(first["msg"]).removeprefix(_VALUE_ERROR_PREFIX)


class _EnvironmentSelector(BaseSettings):
    """Lee solo ``SRI_DESCARGAS_ENV``: el entorno del proceso prevalece sobre ``ambiente.env``."""

    model_config = SettingsConfigDict(
        env_prefix=ENV_PREFIX, env_file_encoding="utf-8", extra="ignore", frozen=True
    )

    env: str = ""


def resolve_environment(env_file: str | Path = ENVIRONMENT_FILE) -> str:
    """Resuelve el ambiente con ``SRI_DESCARGAS_ENV``, del entorno o de ``ambiente.env``.

    Args:
        env_file: Archivo local donde buscar la variable si el entorno no la define.

    Returns:
        ``dev``, ``qa`` o ``prod``.

    Raises:
        SettingsError: Si la variable no está definida o su valor no es ``dev``, ``qa`` ni ``prod``.
    """
    valid = ", ".join(ENVIRONMENTS)
    arguments: dict[str, Any] = {"_env_file": env_file}
    environment = _EnvironmentSelector(**arguments).env.strip().lower()
    if not environment:
        raise SettingsError(
            f"Falta la variable {ENVIRONMENT_VARIABLE}. Defínala en {ENVIRONMENT_FILE} o en el "
            f"entorno (valores válidos: {valid})."
        )
    if environment not in ENVIRONMENTS:
        raise SettingsError(f"{ENVIRONMENT_VARIABLE} debe ser uno de: {valid}.")
    return environment


def load_app_settings(
    cli_port: str | None = None, env_files: Sequence[str | Path] | None = None
) -> AppSettings:
    """Resuelve la configuración: argumento, entorno, ``.env`` local y ``.env.<ambiente>``.

    Args:
        cli_port: Valor del argumento ``--port``, o ``None`` si no se indicó.
        env_files: Archivos a leer, del de menor al de mayor prioridad; por defecto
            ``.env.<ambiente>`` y ``.env`` de la carpeta de ejecución.

    Returns:
        La configuración resuelta.

    Raises:
        SettingsError: Si el ambiente es desconocido, falta su archivo o una variable, o un valor
            es inválido; el mensaje nombra la variable o el archivo.
    """
    if env_files:
        files: Sequence[str | Path] = env_files
        environment_file = ", ".join(str(file) for file in env_files)
    else:
        environment_file = environment_file_name(resolve_environment())
        if not Path(environment_file).is_file():
            raise SettingsError(f"No se encontró el archivo de ambiente {environment_file}.")
        files = (environment_file, LOCAL_ENV_FILE)
    arguments: dict[str, Any] = {"_env_file": tuple(files)}
    try:
        if cli_port is not None:
            arguments["port"] = _parse_port(cli_port, PORT_ARGUMENT)
        return AppSettings(**arguments)
    except ValidationError as error:
        raise SettingsError(_first_message(error, environment_file)) from error
    except ValueError as error:
        raise SettingsError(str(error)) from error
