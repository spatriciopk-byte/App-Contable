"""Pruebas unitarias del punto de entrada ``python -m sri_descargas``."""

import pytest

from sri_descargas import __version__
from sri_descargas.__main__ import main


def test_main_muestra_la_version_instalada(capsys: pytest.CaptureFixture[str]) -> None:
    # Ejecutar el punto de entrada
    main()

    # Debe imprimir el nombre del paquete y su versión
    salida = capsys.readouterr().out
    assert salida.strip() == f"sri_descargas {__version__}"
