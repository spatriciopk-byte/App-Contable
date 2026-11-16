"""Pruebas estáticas de WI-002: sin literales de configuración, .env.ejemplo y dependencias."""

import subprocess
import tomllib
from pathlib import Path

import pytest

from sri_descargas.infrastructure.config.app_settings import (
    DEFAULT_HOST,
    DEFAULT_PORT,
    HOST_ENV_VARIABLE,
    PORT_ENV_VARIABLE,
)

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "src" / "sri_descargas"
CONFIG_MODULE = SOURCE / "infrastructure" / "config" / "app_settings.py"


@pytest.mark.tc("WI-002/TC-009")
def test_los_valores_por_defecto_solo_aparecen_en_la_clase_de_configuracion() -> None:
    literals = (DEFAULT_HOST, str(DEFAULT_PORT))
    offenders = [
        f"{path.relative_to(ROOT)}: {literal}"
        for path in SOURCE.rglob("*.py")
        if path != CONFIG_MODULE
        for literal in literals
        if literal in path.read_text(encoding="utf-8")
    ]

    assert offenders == []


@pytest.mark.tc("WI-002/TC-010")
def test_env_ejemplo_documenta_cada_variable_con_su_valor_por_defecto() -> None:
    template = (ROOT / ".env.ejemplo").read_text(encoding="utf-8")

    assert f"{HOST_ENV_VARIABLE}={DEFAULT_HOST}" in template
    assert f"{PORT_ENV_VARIABLE}={DEFAULT_PORT}" in template
    for variable in (HOST_ENV_VARIABLE, PORT_ENV_VARIABLE):
        documented = [line for line in template.splitlines() if variable in line]
        assert any(line.startswith("#") for line in documented)


@pytest.mark.tc("WI-002/TC-011")
def test_dotenv_esta_ignorado_y_su_plantilla_no() -> None:
    def ignored(name: str) -> bool:
        result = subprocess.run(
            ["git", "check-ignore", "--quiet", name],
            cwd=ROOT,
            check=False,
        )
        return result.returncode == 0

    assert ignored(".env")
    assert not ignored(".env.ejemplo")


@pytest.mark.tc("WI-002/TC-012")
def test_pydantic_settings_esta_declarado_en_los_tres_archivos() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    declared = pyproject["project"]["dependencies"]

    assert any(entry.startswith("pydantic-settings") for entry in declared)
    for name in ("requirements.txt", "requirements-dev.txt"):
        lines = (ROOT / name).read_text(encoding="utf-8").splitlines()
        assert any(line.startswith("pydantic-settings==") for line in lines), name
