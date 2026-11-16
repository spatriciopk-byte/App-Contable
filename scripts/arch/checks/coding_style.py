"""Fitness functions del estándar de estilo de código (docs/standards/coding-style.md)."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from protocolo import RAIZ, Estandar, Resultado  # noqa: E402

standard = Estandar("coding-style")

# Carpetas auditadas; los laboratorios quedan fuera por diseño
AUDITED_DIRS = ("src", "tests", "scripts")
EXCLUDED_PARTS = ("laboratorios", ".venv", "__pycache__")


def _python_files() -> list[Path]:
    """Lista los archivos Python auditados, sin laboratorios ni entornos virtuales."""
    files: list[Path] = []
    for folder in AUDITED_DIRS:
        for path in (RAIZ / folder).rglob("*.py"):
            if not any(part in EXCLUDED_PARTS for part in path.parts):
                files.append(path)
    return sorted(files)


def _identifiers(tree: ast.AST) -> list[str]:
    """Extrae los nombres definidos o referenciados en un árbol sintáctico."""
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            names.append(node.name)
        elif isinstance(node, ast.Name):
            names.append(node.id)
        elif isinstance(node, ast.arg):
            names.append(node.arg)
        elif isinstance(node, ast.Attribute):
            names.append(node.attr)
    return names


# coding-style/CR-002 — Los identificadores NO DEBEN contener tildes ni ñ.
def ascii_identifiers() -> Resultado:
    """Busca identificadores con caracteres no ASCII en src/, tests/ y scripts/."""
    offenders: list[str] = []
    for path in _python_files():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        offenders.extend(
            f"{path.relative_to(RAIZ)}: {name}" for name in _identifiers(tree) if not name.isascii()
        )
    if offenders:
        return False, "identificadores no ASCII: " + "; ".join(sorted(set(offenders))[:5])
    return True, "todos los identificadores son ASCII"


standard.check(
    "CR-002",
    "bloqueante",
    "identificadores sin tildes ni ñ en src, tests y scripts",
    ascii_identifiers,
)


# coding-style/CR-011 — Todo archivo .py DEBE comenzar con un docstring de módulo.
def module_summary() -> Resultado:
    """Verifica que cada archivo tenga docstring de módulo (salvo __init__ vacíos en tests)."""
    missing: list[str] = []
    for path in _python_files():
        source = path.read_text(encoding="utf-8")
        if path.name == "__init__.py" and "tests" in path.parts and not source.strip():
            continue
        docstring = ast.get_docstring(ast.parse(source))
        if not docstring or not docstring.strip():
            missing.append(str(path.relative_to(RAIZ)))
    if missing:
        return False, "sin resumen de archivo: " + ", ".join(missing[:5])
    return True, "todos los archivos tienen resumen"


standard.check(
    "CR-011",
    "bloqueante",
    "docstring de módulo al inicio de cada archivo",
    module_summary,
)

standard.terminar()
