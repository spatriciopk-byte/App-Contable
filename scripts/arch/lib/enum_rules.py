"""Regla de ubicación de enum: carpeta enums/ y archivo *_enum.py (architecture/CR-007)."""

from __future__ import annotations

import ast
from collections.abc import Iterable
from pathlib import Path

# Clases base de la biblioteca estándar que convierten una clase en enumeración
ENUM_BASES = frozenset({"Enum", "StrEnum", "IntEnum", "Flag", "IntFlag"})
ENUMS_FOLDER = "enums"
ENUM_FILE_SUFFIX = "_enum.py"


def _base_name(node: ast.expr) -> str | None:
    """Devuelve el nombre de una clase base, sea ``StrEnum`` o ``enum.StrEnum``."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _enum_class_names(tree: ast.AST) -> list[str]:
    """Lista las clases del árbol que heredan directamente de una base de enumeración."""
    return [
        node.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef)
        and any(_base_name(base) in ENUM_BASES for base in node.bases)
    ]


def find_misplaced_enums(files: Iterable[Path], root: Path) -> list[str]:
    """Busca enum que no estén en una carpeta ``enums/`` o cuyo archivo no termine en ``_enum.py``.

    Args:
        files: Archivos Python a revisar.
        root: Raíz del repositorio, para informar rutas relativas.

    Returns:
        Una línea por cada incumplimiento, con la ruta relativa, la clase y el motivo; vacía si
        todos los enum están bien ubicados.
    """
    violations: list[str] = []
    for path in files:
        names = _enum_class_names(ast.parse(path.read_text(encoding="utf-8")))
        if not names:
            continue
        reasons: list[str] = []
        if path.parent.name != ENUMS_FOLDER:
            reasons.append(f"debe estar en una carpeta {ENUMS_FOLDER}/")
        if not path.name.endswith(ENUM_FILE_SUFFIX):
            reasons.append(f"el archivo debe terminar en {ENUM_FILE_SUFFIX}")
        if reasons:
            relative = path.relative_to(root).as_posix()
            violations.append(f"{relative}: {', '.join(names)} ({' y '.join(reasons)})")
    return violations
