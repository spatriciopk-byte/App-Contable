"""Punto de entrada: `python -m sri_descargas` arranca la API local; `--version` la versión."""

import argparse
import sys
from collections.abc import Sequence

from sri_descargas import __version__
from sri_descargas.infrastructure.config.app_settings import (
    DEFAULT_PORT,
    PORT_ARGUMENT,
    PORT_ENV_VARIABLE,
    SettingsError,
    load_app_settings,
)
from sri_descargas.interfaces.api.server import ServerStartError, run_server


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
        help=f"puerto de la API (por defecto {DEFAULT_PORT}; también {PORT_ENV_VARIABLE})",
    )
    arguments = parser.parse_args(argv)

    if arguments.version:
        print(f"sri_descargas {__version__}")
        return 0
    try:
        run_server(load_app_settings(arguments.port))
    except (SettingsError, ServerStartError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
