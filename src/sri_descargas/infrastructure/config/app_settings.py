"""Configuración de arranque del motor: host, puerto, lista blanca, carpetas y ejecutor.

Ningún valor de despliegue está escrito en el código: host, puerto, archivo de lista blanca, las
carpetas de destino, logs y perfiles del navegador y el ejecutor se definen en ``.env.<ambiente>``
(``.env.dev``, ``.env.qa`` o ``.env.prod``). El ambiente se elige con la variable
``SRI_DESCARGAS_ENV``, definida en el entorno del proceso o en el archivo ``ambiente.env``; no hay
ambiente por defecto. La precedencia es: argumento ``--port``, variable de entorno del proceso,
``.env`` local y ``.env.<ambiente>``.
"""

import os
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from pydantic import ValidationError, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from sri_descargas.domain.enums.runner_kind_enum import RunnerKind

ENV_PREFIX = "SRI_DESCARGAS_"
ENVIRONMENT_VARIABLE = f"{ENV_PREFIX}ENV"
HOST_ENV_VARIABLE = f"{ENV_PREFIX}HOST"
PORT_ENV_VARIABLE = f"{ENV_PREFIX}PORT"
ALLOWLIST_ENV_VARIABLE = f"{ENV_PREFIX}ALLOWLIST_FILE"
OUTPUT_DIR_ENV_VARIABLE = f"{ENV_PREFIX}OUTPUT_DIR"
LOGS_DIR_ENV_VARIABLE = f"{ENV_PREFIX}LOGS_DIR"
PROFILES_DIR_ENV_VARIABLE = f"{ENV_PREFIX}PROFILES_DIR"
RUNNER_ENV_VARIABLE = f"{ENV_PREFIX}RUNNER"
LISTING_MAX_BYTES_ENV_VARIABLE = f"{ENV_PREFIX}LISTING_MAX_BYTES"
PORT_ARGUMENT = "--port"
OUTPUT_DIR_ARGUMENT = "--output-dir"
LOGS_DIR_ARGUMENT = "--logs-dir"
PROFILES_DIR_ARGUMENT = "--profiles-dir"
# Los nombres de ambiente son parte del contrato; sus valores viven en los archivos .env.<ambiente>
ENVIRONMENTS = ("dev", "qa", "prod")
LOCAL_ENV_FILE = ".env"
ENVIRONMENT_FILE = "ambiente.env"
# Tamaño máximo del listado que se sube a POST /v1/downloads/from-listing (5 MB)
DEFAULT_LISTING_MAX_BYTES = 5 * 1024 * 1024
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


def _parse_directory(raw_value: object, origin: str) -> Path:
    """Convierte un valor a ruta expandiendo ``~`` y variables; vacío lanza ``ValueError``."""
    text = str(raw_value).strip()
    if not text:
        raise ValueError(f"{origin} no puede estar vacío.")
    return Path(os.path.expandvars(os.path.expanduser(text)))


class AppSettings(BaseSettings):
    """Valores con los que arranca el motor; todos son obligatorios y no tienen valor por defecto.

    Attributes:
        host: Dirección en la que escucha el servidor; debe figurar en ``[inbound] allowed_hosts``.
        port: Puerto TCP en el que escucha el servidor.
        allowlist_file: Archivo TOML con la lista blanca de orígenes, hosts y dominios.
        output_dir: Carpeta de destino de los archivos descargados.
        logs_dir: Carpeta de los logs de la bitácora del bot.
        profiles_dir: Carpeta donde se crea el perfil de Edge de cada trabajo; es nuevo en cada
            trabajo (se borra al empezar y al terminar) y nunca guarda la clave del SRI.
        runner: Ejecutor de los trabajos: ``real`` (portal y web service del SRI) o ``simulado``.
        listing_max_bytes: Tamaño máximo en bytes del listado subido a
            ``POST /v1/downloads/from-listing``; el valor de referencia es de 5 MB.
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
    output_dir: Path
    logs_dir: Path
    profiles_dir: Path
    runner: RunnerKind
    listing_max_bytes: int

    @field_validator("host", mode="before")
    @classmethod
    def _validate_host(cls, value: object) -> str:
        """Rechaza un host vacío; que figure en la lista blanca lo comprueba el arranque."""
        host = str(value).strip()
        if not host:
            raise ValueError(f"{HOST_ENV_VARIABLE} no puede estar vacío.")
        return host

    @field_validator("output_dir", mode="before")
    @classmethod
    def _validate_output_dir(cls, value: object) -> Path:
        """Expande ``~`` y las variables de entorno y rechaza una carpeta vacía."""
        return _parse_directory(value, OUTPUT_DIR_ENV_VARIABLE)

    @field_validator("logs_dir", mode="before")
    @classmethod
    def _validate_logs_dir(cls, value: object) -> Path:
        """Expande ``~`` y las variables de entorno y rechaza una carpeta vacía."""
        return _parse_directory(value, LOGS_DIR_ENV_VARIABLE)

    @field_validator("profiles_dir", mode="before")
    @classmethod
    def _validate_profiles_dir(cls, value: object) -> Path:
        """Expande ``~`` y las variables de entorno y rechaza una carpeta vacía."""
        return _parse_directory(value, PROFILES_DIR_ENV_VARIABLE)

    @field_validator("runner", mode="before")
    @classmethod
    def _validate_runner(cls, value: object) -> RunnerKind:
        """Acepta ``real`` o ``simulado`` (sin distinguir mayúsculas) y rechaza otro valor."""
        text = str(value).strip().lower()
        try:
            return RunnerKind(text)
        except ValueError:
            valid = ", ".join(kind.value for kind in RunnerKind)
            raise ValueError(f"{RUNNER_ENV_VARIABLE} debe ser uno de: {valid}.") from None

    @field_validator("listing_max_bytes", mode="before")
    @classmethod
    def _validate_listing_max_bytes(cls, value: object) -> int:
        """Rechaza un tamaño máximo que no sea un entero positivo de bytes."""
        try:
            size = int(str(value).strip())
        except ValueError:
            size = 0
        if size <= 0:
            raise ValueError(f"{LISTING_MAX_BYTES_ENV_VARIABLE} debe ser un entero positivo.")
        return size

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


def _cli_overrides(
    cli_port: str | None,
    cli_output_dir: str | None,
    cli_logs_dir: str | None,
    cli_profiles_dir: str | None,
) -> dict[str, Any]:
    """Convierte los argumentos de línea de comandos indicados en valores de configuración."""
    overrides: dict[str, Any] = {}
    if cli_port is not None:
        overrides["port"] = _parse_port(cli_port, PORT_ARGUMENT)
    if cli_output_dir is not None:
        overrides["output_dir"] = _parse_directory(cli_output_dir, OUTPUT_DIR_ARGUMENT)
    if cli_logs_dir is not None:
        overrides["logs_dir"] = _parse_directory(cli_logs_dir, LOGS_DIR_ARGUMENT)
    if cli_profiles_dir is not None:
        overrides["profiles_dir"] = _parse_directory(cli_profiles_dir, PROFILES_DIR_ARGUMENT)
    return overrides


def load_app_settings(
    cli_port: str | None = None,
    env_files: Sequence[str | Path] | None = None,
    cli_output_dir: str | None = None,
    cli_logs_dir: str | None = None,
    cli_profiles_dir: str | None = None,
) -> AppSettings:
    """Resuelve la configuración: argumento, entorno, ``.env`` local y ``.env.<ambiente>``.

    Args:
        cli_port: Valor del argumento ``--port``, o ``None`` si no se indicó.
        env_files: Archivos a leer, del de menor al de mayor prioridad; por defecto
            ``.env.<ambiente>`` y ``.env`` de la carpeta de ejecución.
        cli_output_dir: Valor del argumento ``--output-dir``, o ``None`` si no se indicó.
        cli_logs_dir: Valor del argumento ``--logs-dir``, o ``None`` si no se indicó.
        cli_profiles_dir: Valor del argumento ``--profiles-dir``, o ``None`` si no se indicó.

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
        arguments.update(_cli_overrides(cli_port, cli_output_dir, cli_logs_dir, cli_profiles_dir))
        return AppSettings(**arguments)
    except ValidationError as error:
        raise SettingsError(_first_message(error, environment_file)) from error
    except ValueError as error:
        raise SettingsError(str(error)) from error
