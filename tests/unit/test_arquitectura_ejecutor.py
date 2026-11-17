"""Verifica que endpoints y casos de uso dependen del puerto de ejecución y no de su código."""

import ast
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[2] / "src" / "sri_descargas"
# Capas que no conocen implementaciones concretas del ejecutor (la composición está en app.py)
PROTECTED = [
    SOURCE / "application",
    SOURCE / "interfaces" / "api" / "routers",
    SOURCE / "interfaces" / "api" / "schemas",
]


def _infrastructure_imports(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            module = node.module
        elif isinstance(node, ast.Import):
            module = node.names[0].name
        else:
            continue
        if module.startswith("sri_descargas.infrastructure"):
            found.append(f"{path.relative_to(SOURCE)}: {module}")
    return found


@pytest.mark.tc("US-002/TC-045")
def test_endpoints_y_casos_de_uso_no_importan_la_infraestructura() -> None:
    offenders = [
        item
        for folder in PROTECTED
        for path in folder.rglob("*.py")
        for item in _infrastructure_imports(path)
    ]

    assert offenders == []
