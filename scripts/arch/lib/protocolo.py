"""Utilidades compartidas por los chequeos de arquitectura (fitness functions).

Contrato de salida de cada chequeo: una línea por criterio con el formato
``PASS|FAIL|WARN <slug-estándar>/CR-XXX — detalle``. Un criterio ``bloqueante`` que falla
imprime ``FAIL`` y hace que el archivo de checks termine con código 1; uno ``warning``
imprime ``WARN`` y no cambia el código de salida.
"""

from __future__ import annotations

import sys
import tomllib
from collections.abc import Callable
from pathlib import Path
from typing import Any

# Raíz del repositorio: scripts/arch/lib/protocolo.py -> tres niveles arriba
RAIZ = Path(__file__).resolve().parents[3]

# Resultado de un chequeo: (cumple, detalle legible en español)
Resultado = tuple[bool, str]


class Estandar:
    """Agrupa y ejecuta los chequeos de un estándar de ``docs/standards/``.

    Args:
        slug: Slug del estándar (nombre del archivo en ``docs/standards/`` sin extensión).
    """

    def __init__(self, slug: str) -> None:
        """Inicializa el estándar sin fallos registrados."""
        # Forzar UTF-8 en la consola de Windows para mostrar tildes
        sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        self.slug = slug
        self.hubo_fallo_bloqueante = False

    def check(
        self, cr: str, enfoque: str, descripcion: str, funcion: Callable[[], Resultado]
    ) -> None:
        """Ejecuta un chequeo e imprime su línea de protocolo.

        Args:
            cr: Identificador del criterio (``CR-XXX``).
            enfoque: ``bloqueante`` o ``warning``.
            descripcion: Qué se valida, en una frase.
            funcion: Función sin argumentos que devuelve ``(cumple, detalle)``.
        """
        try:
            cumple, detalle = funcion()
        except Exception as error:  # un chequeo roto se reporta como fallo, no se oculta
            cumple, detalle = False, f"error al ejecutar el chequeo: {error}"
        if cumple:
            estado = "PASS"
        elif enfoque == "warning":
            estado = "WARN"
        else:
            estado = "FAIL"
            self.hubo_fallo_bloqueante = True
        print(f"{estado} {self.slug}/{cr} — {descripcion}: {detalle}")

    def terminar(self) -> None:
        """Finaliza el proceso con código 1 si algún criterio bloqueante falló."""
        sys.exit(1 if self.hubo_fallo_bloqueante else 0)


def leer_pyproject() -> dict[str, Any]:
    """Lee ``pyproject.toml`` de la raíz del repositorio.

    Returns:
        El contenido del archivo como diccionario.
    """
    with (RAIZ / "pyproject.toml").open("rb") as archivo:
        return tomllib.load(archivo)


def leer_texto(ruta_relativa: str) -> str:
    """Lee un archivo de texto de la raíz del repositorio en UTF-8.

    Args:
        ruta_relativa: Ruta relativa a la raíz del repositorio.

    Returns:
        El contenido del archivo, o cadena vacía si no existe.
    """
    ruta = RAIZ / ruta_relativa
    return ruta.read_text(encoding="utf-8") if ruta.exists() else ""


def config_ruff_lint() -> dict[str, Any]:
    """Devuelve la sección ``[tool.ruff.lint]`` de ``pyproject.toml``."""
    seccion: dict[str, Any] = leer_pyproject().get("tool", {}).get("ruff", {}).get("lint", {})
    return seccion


def prohibiciones_ruff() -> dict[str, Any]:
    """Devuelve las importaciones prohibidas (banned-api) configuradas en Ruff."""
    prohibidas: dict[str, Any] = (
        config_ruff_lint().get("flake8-tidy-imports", {}).get("banned-api", {})
    )
    return prohibidas


def regla_tid_activa() -> bool:
    """Indica si la regla de importaciones prohibidas de Ruff (TID251) está seleccionada."""
    seleccion: list[str] = config_ruff_lint().get("select", [])
    return any(regla in ("TID", "TID2", "TID25", "TID251") for regla in seleccion)
