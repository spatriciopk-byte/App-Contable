"""Prueba de integración: el motor no arranca si no puede crear o escribir sus carpetas."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.tc("US-002/TC-048")
@pytest.mark.parametrize("option", ["--output-dir", "--logs-dir", "--profiles-dir"])
def test_el_proceso_termina_con_codigo_1_y_un_mensaje_en_espanol(
    tmp_path: Path, option: str
) -> None:
    blocker = tmp_path / "archivo.txt"
    blocker.write_text("no es una carpeta", encoding="utf-8")
    target = blocker / "carpeta"

    result = subprocess.run(
        [sys.executable, "-m", "sri_descargas", option, str(target)],
        cwd=ROOT,
        env={
            **os.environ,
            "SRI_DESCARGAS_OUTPUT_DIR": str(tmp_path / "salida"),
            "SRI_DESCARGAS_LOGS_DIR": str(tmp_path / "bitacora"),
            "SRI_DESCARGAS_PROFILES_DIR": str(tmp_path / "perfiles"),
        },
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )

    assert result.returncode == 1
    assert str(target) in result.stderr
    assert "No se puede crear o escribir" in result.stderr
    assert result.stdout == ""
