"""Adaptador que lee la lista blanca desde un archivo TOML (la ruta la define la configuración)."""

import tomllib
from pathlib import Path
from typing import Any

from sri_descargas.domain.allowlist import (
    DOMAINS_LOCATION,
    HOSTS_LOCATION,
    ORIGINS_LOCATION,
    Allowlist,
    AllowlistError,
)

# Secciones y claves del archivo: (sección, clave, ubicación para los mensajes)
_ENTRIES = (
    ("cors", "allowed_origins", ORIGINS_LOCATION),
    ("inbound", "allowed_hosts", HOSTS_LOCATION),
    ("outbound", "allowed_domains", DOMAINS_LOCATION),
)


def _read_list(data: dict[str, Any], section: str, key: str, location: str) -> tuple[str, ...]:
    """Obtiene una lista de textos de una sección o lanza ``AllowlistError`` nombrándola."""
    table = data.get(section)
    if not isinstance(table, dict):
        raise AllowlistError(f"Falta la sección [{section}] en la lista blanca.")
    if key not in table:
        raise AllowlistError(f"{location}: falta la clave.")
    values = table[key]
    if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
        raise AllowlistError(f"{location}: debe ser una lista de textos.")
    return tuple(values)


class TomlAllowlistProvider:
    """Lee y valida la lista blanca de un archivo TOML.

    Args:
        path: Ruta del archivo de lista blanca.
    """

    def __init__(self, path: Path) -> None:
        """Guarda la ruta del archivo; no lo lee hasta ``load``."""
        self._path = path

    def load(self) -> Allowlist:
        """Lee el archivo y devuelve la lista blanca validada.

        Returns:
            La lista blanca con sus tres listas.

        Raises:
            AllowlistError: Si el archivo no existe, no es TOML válido o su contenido es inválido.
        """
        try:
            text = self._path.read_text(encoding="utf-8")
        except FileNotFoundError as error:
            raise AllowlistError(
                f"No se encontró el archivo de lista blanca: {self._path}."
            ) from error
        except (OSError, UnicodeDecodeError) as error:
            raise AllowlistError(
                f"No se pudo leer el archivo de lista blanca: {self._path}."
            ) from error
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as error:
            raise AllowlistError(
                f"El archivo de lista blanca {self._path} no es un TOML válido: {error}."
            ) from error
        values = {
            key: _read_list(data, section, key, location) for section, key, location in _ENTRIES
        }
        return Allowlist(**values)
