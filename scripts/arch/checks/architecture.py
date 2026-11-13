"""Fitness functions del estándar de arquitectura (docs/standards/architecture.md)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from protocolo import RAIZ, Estandar, Resultado, prohibiciones_ruff, regla_tid_activa  # noqa: E402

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

estandar.terminar()
