"""Fitness functions del estándar de arquitectura (docs/standards/architecture.md)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from enum_rules import find_misplaced_enums  # noqa: E402
from protocolo import (  # noqa: E402
    RAIZ,
    Estandar,
    Resultado,
    config_ruff_lint,
    prohibiciones_ruff,
    regla_tid_activa,
)

estandar = Estandar("architecture")


# architecture/CR-001 — El dominio NO DEBE importar de otras capas ni de librerías de terceros.
# Ejecuta el contrato "dominio-aislado" de import-linter (configurado en pyproject.toml).
def dominio_aislado() -> Resultado:
    """Ejecuta import-linter solo para el contrato del dominio."""
    lint_imports = Path(sys.executable).parent / "lint-imports"
    proceso = subprocess.run(
        [str(lint_imports), "--no-logo", "--contract", "dominio-aislado"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if proceso.returncode == 0:
        return True, "contrato cumplido"
    return False, "contrato roto; ejecutar lint-imports para ver las importaciones prohibidas"


estandar.check(
    "CR-001",
    "bloqueante",
    "domain aislado de otras capas y librerías externas [import-linter: dominio-aislado]",
    dominio_aislado,
)


# architecture/CR-002 — src/ NO DEBE importar de tests/ ni de los laboratorios.
# Audita el cableado: Ruff (compuerta propia del proyecto) reporta las violaciones reales.
def prohibicion_tests_activa() -> Resultado:
    """Verifica que Ruff tenga la regla TID activa y ``tests`` en banned-api."""
    if not regla_tid_activa():
        return False, "la regla TID no está en [tool.ruff.lint] select"
    if "tests" not in prohibiciones_ruff():
        return False, "'tests' no está en flake8-tidy-imports.banned-api"
    return True, "configurada"


estandar.check(
    "CR-002",
    "bloqueante",
    "regla que prohíbe importar tests desde src activa [regla ruff: TID251]",
    prohibicion_tests_activa,
)


# architecture/CR-003 — src/ NO DEBE contener bloques duplicados de 6 o más líneas.
# Ejecuta solo la regla duplicate-code de pylint (configurada en [tool.pylint.similarities]).
def no_duplicate_code() -> Resultado:
    """Ejecuta pylint con solo la regla duplicate-code sobre src/."""
    pylint = Path(sys.executable).parent / "pylint"
    process = subprocess.run(
        [str(pylint), "--disable=all", "--enable=duplicate-code", "src"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if process.returncode == 0:
        return True, "sin bloques duplicados"
    return False, "hay código duplicado; ejecutar pylint --enable=duplicate-code src"


estandar.check(
    "CR-003",
    "bloqueante",
    "src sin bloques duplicados de 6 o más líneas [pylint: duplicate-code]",
    no_duplicate_code,
)

# Complejidad ciclomática máxima permitida por función (architecture/CR-004)
MAX_COMPLEXITY = 10


# architecture/CR-004 — Ruff DEBE tener activa C90 con complejidad máxima de 10.
# Audita el cableado: Ruff (compuerta propia) reporta las funciones demasiado complejas.
def complexity_rule_active() -> Resultado:
    """Verifica que Ruff tenga C90 seleccionada y max-complexity <= 10."""
    lint = config_ruff_lint()
    if not any(rule in ("C9", "C90", "C901") for rule in lint.get("select", [])):
        return False, "la regla C90 no está en [tool.ruff.lint] select"
    limit = lint.get("mccabe", {}).get("max-complexity")
    if limit is None or limit > MAX_COMPLEXITY:
        return False, f"max-complexity debe ser <= {MAX_COMPLEXITY} (actual: {limit})"
    return True, f"configurada (max-complexity = {limit})"


estandar.check(
    "CR-004",
    "bloqueante",
    "complejidad ciclomática máxima por función [regla ruff: C901]",
    complexity_rule_active,
)


# architecture/CR-007 — Todo enum de src/ DEBE estar en una carpeta enums/ y en un *_enum.py.
def enums_in_enums_folder() -> Resultado:
    """Verifica la ubicación y el sufijo de los enum del código de producción."""
    files = sorted((RAIZ / "src").rglob("*.py"))
    violations = find_misplaced_enums(files, RAIZ)
    if violations:
        return False, "enum mal ubicados: " + "; ".join(violations[:5])
    return True, "todos los enum están en enums/ con sufijo _enum.py"


estandar.check(
    "CR-007",
    "bloqueante",
    "enum en carpeta enums/ y archivo *_enum.py",
    enums_in_enums_folder,
)

estandar.terminar()
