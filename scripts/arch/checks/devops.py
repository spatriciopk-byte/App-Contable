"""Fitness functions del estándar de dependencias y entorno (docs/standards/devops.md)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from protocolo import Estandar, Resultado, leer_pyproject, leer_texto  # noqa: E402

estandar = Estandar("devops")


def versiones_congeladas(archivo: str) -> dict[str, str]:
    """Lee un requirements*.txt y devuelve las versiones exactas (líneas con ``==``).

    Args:
        archivo: Ruta relativa del archivo de requirements.

    Returns:
        Diccionario ``{nombre normalizado: versión}``.
    """
    versiones: dict[str, str] = {}
    for linea in leer_texto(archivo).splitlines():
        coincidencia = re.match(r"^\s*([A-Za-z0-9_.\-]+)==([^\s;#]+)", linea)
        if coincidencia:
            versiones[canonicalize_name(coincidencia.group(1))] = coincidencia.group(2)
    return versiones


def comparar(dependencias: list[str], archivo: str) -> Resultado:
    """Comprueba que cada dependencia esté congelada con ``==`` y dentro de su rango.

    Args:
        dependencias: Especificaciones PEP 508 declaradas en pyproject.toml.
        archivo: Archivo requirements donde deben estar congeladas.

    Returns:
        ``(cumple, detalle)``.
    """
    if not leer_texto(archivo):
        return False, f"no existe {archivo}"
    congeladas = versiones_congeladas(archivo)
    problemas = []
    for especificacion in dependencias:
        requisito = Requirement(especificacion)
        version = congeladas.get(canonicalize_name(requisito.name))
        if version is None:
            problemas.append(f"{requisito.name} sin versión exacta")
        elif not requisito.specifier.contains(version, prereleases=True):
            problemas.append(f"{requisito.name}=={version} fuera de '{requisito.specifier}'")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(dependencias)} dependencias congeladas y dentro de su rango"


proyecto = leer_pyproject()["project"]
produccion: list[str] = proyecto.get("dependencies", [])
desarrollo: list[str] = proyecto.get("optional-dependencies", {}).get("dev", [])

# devops/CR-001 — Cada dependencia de producción de pyproject.toml DEBE estar congelada
# (==) en requirements.txt con una versión que cumpla su rango.
estandar.check(
    "CR-001",
    "bloqueante",
    "requirements.txt congelado y coherente con pyproject.toml",
    lambda: comparar(produccion, "requirements.txt"),
)

# devops/CR-002 — Las dependencias de producción y de desarrollo DEBEN estar congeladas
# (==) en requirements-dev.txt con versiones que cumplan sus rangos.
estandar.check(
    "CR-002",
    "bloqueante",
    "requirements-dev.txt congelado y coherente con pyproject.toml",
    lambda: comparar(produccion + desarrollo, "requirements-dev.txt"),
)

estandar.terminar()
