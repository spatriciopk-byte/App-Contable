"""Fitness functions del estándar de observabilidad (docs/standards/observability.md)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from protocolo import Estandar, Resultado, config_ruff_lint  # noqa: E402

estandar = Estandar("observability")

# Rutas de src/ autorizadas a usar print(): solo la interfaz de consola
EXCEPCIONES_PERMITIDAS = {
    "src/sri_descargas/__main__.py",
    "src/sri_descargas/interfaces/cli/**",
}


# observability/CR-007 — src/ NO DEBE usar print() fuera de la interfaz de consola.
# Audita el cableado: Ruff (compuerta propia del proyecto) reporta las violaciones reales.
def prohibicion_print_activa() -> Resultado:
    """Verifica que T201 esté activa y que solo la interfaz de consola esté exceptuada en src/."""
    lint = config_ruff_lint()
    if not any(regla in ("T", "T2", "T20", "T201") for regla in lint.get("select", [])):
        return False, "la regla T20 no está en [tool.ruff.lint] select"
    exceptuadas = {
        patron
        for patron, reglas in lint.get("per-file-ignores", {}).items()
        if patron.startswith("src") and any(r in ("T", "T2", "T20", "T201") for r in reglas)
    }
    sobrantes = exceptuadas - EXCEPCIONES_PERMITIDAS
    if sobrantes:
        return False, f"excepciones de T201 no permitidas en src/: {', '.join(sorted(sobrantes))}"
    return True, "configurada"


estandar.check(
    "CR-007",
    "bloqueante",
    "regla que prohíbe print() en src activa [regla ruff: T201]",
    prohibicion_print_activa,
)

estandar.terminar()
