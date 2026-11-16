"""Punto de entrada: `python -m sri_descargas` arranca la API local; `--version` la versión."""

import argparse
import sys
from collections.abc import Sequence

from sri_descargas import __version__
from sri_descargas.application.ports.allowlist_provider import AllowlistProvider
from sri_descargas.domain.allowlist import HOSTS_LOCATION, Allowlist, AllowlistError
from sri_descargas.infrastructure.config.app_settings import (
    HOST_ENV_VARIABLE,
    PORT_ARGUMENT,
    PORT_ENV_VARIABLE,
    AppSettings,
    SettingsError,
    load_app_settings,
)
from sri_descargas.infrastructure.config.toml_allowlist_provider import TomlAllowlistProvider
from sri_descargas.interfaces.api.server import ServerStartError, run_server


def _load_allowlist(settings: AppSettings) -> Allowlist:
    """Carga la lista blanca y exige que el host de escucha figure en ella.

    Raises:
        AllowlistError: Si la lista es inválida o el host de escucha no figura en ella.
    """
    provider: AllowlistProvider = TomlAllowlistProvider(settings.allowlist_file)
    allowlist = provider.load()
    if not allowlist.is_host_allowed(settings.host):
        raise AllowlistError(
            f"{HOST_ENV_VARIABLE} no figura en {HOSTS_LOCATION}. "
            "Agréguelo a la lista o use un host permitido."
        )
    return allowlist


def main(argv: Sequence[str] | None = None) -> int:
    """Arranca el servidor de la API local o muestra la versión instalada.

    Args:
        argv: Argumentos de línea de comandos; por defecto los del proceso.

    Returns:
        Código de salida: 0 si terminó bien, 1 si la configuración o el arranque fallaron.
    """
    parser = argparse.ArgumentParser(
        prog="sri_descargas", description="Motor local de descargas de comprobantes del SRI."
    )
    parser.add_argument("--version", action="store_true", help="muestra la versión y termina")
    parser.add_argument(
        PORT_ARGUMENT,
        help=f"puerto de la API (también {PORT_ENV_VARIABLE}; ver .env.<ambiente>)",
    )
    arguments = parser.parse_args(argv)

    if arguments.version:
        print(f"sri_descargas {__version__}")
        return 0
    try:
        settings = load_app_settings(arguments.port)
        run_server(settings, _load_allowlist(settings))
    except (SettingsError, AllowlistError, ServerStartError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
