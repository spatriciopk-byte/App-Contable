"""Prueba de integración: el paquete instalado se ejecuta como proceso independiente."""

import subprocess
import sys

import pytest

from sri_descargas import __version__


@pytest.mark.integration
def test_modulo_se_ejecuta_como_proceso() -> None:
    # Lanzar el módulo en un proceso aparte, como lo haría el usuario o el ejecutable
    resultado = subprocess.run(
        [sys.executable, "-m", "sri_descargas", "--version"],
        capture_output=True,
        text=True,
        check=True,
    )

    assert __version__ in resultado.stdout
