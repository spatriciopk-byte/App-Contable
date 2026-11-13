"""Punto de entrada: permite ejecutar ``python -m sri_descargas``."""

from sri_descargas import __version__


def main() -> None:
    """Muestra la versión instalada del motor (punto de partida hasta tener la CLI real)."""
    print(f"sri_descargas {__version__}")


if __name__ == "__main__":
    main()
