"""Fitness functions del estándar de dependencias y entorno (docs/standards/devops.md)."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from protocolo import RAIZ, Estandar, Resultado, leer_pyproject, leer_texto  # noqa: E402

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

# devops/CR-003 — Los valores de despliegue de .env.dev NO DEBEN estar escritos en src/.
# devops/CR-004 — Los archivos de ambiente DEBEN definir y documentar cada variable obligatoria.
AMBIENTES = ("dev", "qa", "prod")
VARIABLES_OBLIGATORIAS = (
    "SRI_DESCARGAS_HOST",
    "SRI_DESCARGAS_PORT",
    "SRI_DESCARGAS_ALLOWLIST_FILE",
)


def leer_variables(archivo: str) -> dict[str, str]:
    """Lee las líneas ``NOMBRE=valor`` de un archivo de ambiente."""
    valores: dict[str, str] = {}
    for linea in leer_texto(archivo).splitlines():
        if "=" in linea and not linea.startswith("#"):
            nombre, valor = linea.split("=", 1)
            valores[nombre.strip()] = valor.strip()
    return valores


def sin_valores_de_despliegue_en_el_codigo() -> Resultado:
    """Busca en src/ el host, el puerto y la ruta de la lista blanca definidos en ``.env.dev``."""
    variables = leer_variables(".env.dev")
    literales = [variables[nombre] for nombre in VARIABLES_OBLIGATORIAS if variables.get(nombre)]
    literales.append("config/allowlist")
    infractores = sorted(
        {
            f"{ruta.relative_to(RAIZ).as_posix()}: {literal}"
            for ruta in (RAIZ / "src").rglob("*.py")
            for literal in literales
            if literal in ruta.read_text(encoding="utf-8")
        }
    )
    if infractores:
        return False, f"valores de despliegue escritos en el código: {', '.join(infractores)}"
    return True, "ningún valor de despliegue está escrito en src/"


estandar.check(
    "CR-003",
    "bloqueante",
    "valores de despliegue solo en los archivos de ambiente",
    sin_valores_de_despliegue_en_el_codigo,
)


def ambientes_definidos_y_documentados() -> Resultado:
    """Verifica que cada ``.env.<ambiente>`` defina y comente cada variable obligatoria."""
    for ambiente in AMBIENTES:
        archivo = f".env.{ambiente}"
        if not (RAIZ / archivo).exists():
            return False, f"falta {archivo}"
        lineas = leer_texto(archivo).splitlines()
        variables = leer_variables(archivo)
        for variable in VARIABLES_OBLIGATORIAS:
            if not variables.get(variable):
                return False, f"{archivo}: falta {variable}"
            posicion = next(i for i, linea in enumerate(lineas) if linea.startswith(f"{variable}="))
            if not any(
                linea.startswith("#") and variable in linea for linea in lineas[: posicion + 1]
            ):
                return False, f"{archivo}: {variable} sin comentario"
    return True, "tres ambientes con sus variables definidas y documentadas"


estandar.check(
    "CR-004",
    "bloqueante",
    "archivos de ambiente con sus variables definidas y documentadas",
    ambientes_definidos_y_documentados,
)

estandar.terminar()
