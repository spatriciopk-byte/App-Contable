"""Fitness functions del estándar de seguridad (docs/standards/security.md)."""

from __future__ import annotations

import re
import subprocess
import sys
import tomllib
from pathlib import Path

from packaging.utils import canonicalize_name

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from protocolo import (  # noqa: E402
    RAIZ,
    Estandar,
    Resultado,
    leer_pyproject,
    leer_texto,
    prohibiciones_ruff,
    regla_tid_activa,
)

estandar = Estandar("security")

# Librerías de resolución de captcha prohibidas por ADR-001: {paquete pip: módulo importable}
LIBRERIAS_CAPTCHA = {
    "2captcha-python": "twocaptcha",
    "anticaptchaofficial": "anticaptchaofficial",
    "python-anticaptcha": "python_anticaptcha",
    "capsolver": "capsolver",
    "capmonster-python": "capmonster_python",
    "playwright-recaptcha": "playwright_recaptcha",
    "pypasser": "pypasser",
}

# Módulo único donde DEBEN vivir los selectores y URLs del portal SRI en Línea
MODULO_SELECTORES = "src/sri_descargas/infrastructure/sri_portal/portal_selectors.py"


def resolve_hook_path(hook_name: str) -> Path:
    """Devuelve la ruta del gancho de git, también dentro de un worktree.

    En un worktree ``.git`` es un archivo y los ganchos viven en el directorio común del
    repositorio, por lo que se le pregunta a git en vez de asumir ``RAIZ/.git/hooks``.

    Args:
        hook_name: Nombre del gancho, por ejemplo ``pre-commit``.

    Returns:
        La ruta absoluta del gancho (exista o no).
    """
    process = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-path", f"hooks/{hook_name}"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    output = process.stdout.strip()
    if process.returncode == 0 and output:
        return Path(output)
    return RAIZ / ".git" / "hooks" / hook_name


# security/CR-001 — El repositorio NO DEBE contener credenciales ni secretos.
# Audita el cableado: detect-secrets corre en pre-commit y es quien bloquea el commit.
def detect_secrets_activo() -> Resultado:
    """Verifica el gancho de pre-commit, la línea base y la instalación del gancho en git."""
    if "detect-secrets-hook" not in leer_texto(".pre-commit-config.yaml"):
        return False, "falta el gancho detect-secrets en .pre-commit-config.yaml"
    if not (RAIZ / ".secrets.baseline").exists():
        return False, "falta .secrets.baseline"
    if not resolve_hook_path("pre-commit").exists():
        return False, "pre-commit no está instalado en git (ejecutar pre-commit install)"
    return True, "gancho, línea base e instalación presentes"


estandar.check(
    "CR-001",
    "bloqueante",
    "detección de secretos activa antes de cada commit [detect-secrets]",
    detect_secrets_activo,
)


# security/CR-002 — .gitignore DEBE excluir .env, datos/ y las salidas de los laboratorios.
def gitignore_protege_datos() -> Resultado:
    """Verifica que .gitignore contenga las entradas obligatorias."""
    lineas = {linea.strip() for linea in leer_texto(".gitignore").splitlines()}
    obligatorias = [".env", ".sdd-devkit/.env", "datos/", "tests/laboratorios/**/salida/"]
    faltantes = [entrada for entrada in obligatorias if entrada not in lineas]
    if faltantes:
        return False, f"faltan en .gitignore: {', '.join(faltantes)}"
    return True, "entradas obligatorias presentes"


estandar.check(
    "CR-002", "bloqueante", ".gitignore protege datos y credenciales", gitignore_protege_datos
)


# security/CR-003 — NO DEBEN usarse librerías ni servicios de resolución de captcha.
# Revisa las dependencias declaradas (estado real) y el cableado de la prohibición en Ruff.
def sin_resolucion_captcha() -> Resultado:
    """Busca librerías de captcha en las dependencias y verifica la prohibición en Ruff."""
    # Solo se revisan las declaraciones de dependencias, no el resto de la configuración
    proyecto = leer_pyproject().get("project", {})
    declaradas: list[str] = list(proyecto.get("dependencies", []))
    for grupo in proyecto.get("optional-dependencies", {}).values():
        declaradas.extend(grupo)
    for archivo in ("requirements.txt", "requirements-dev.txt"):
        declaradas.extend(leer_texto(archivo).splitlines())
    nombres = set()
    for linea in declaradas:
        coincidencia = re.match(r"^\s*([A-Za-z0-9_.\-]+)", linea)
        if coincidencia:
            nombres.add(canonicalize_name(coincidencia.group(1)))
    encontradas = [p for p in LIBRERIAS_CAPTCHA if canonicalize_name(p) in nombres]
    if encontradas:
        return False, f"dependencias prohibidas declaradas: {', '.join(encontradas)}"
    if not regla_tid_activa():
        return False, "la regla TID no está activa en Ruff"
    sin_prohibir = [m for m in LIBRERIAS_CAPTCHA.values() if m not in prohibiciones_ruff()]
    if sin_prohibir:
        return False, f"módulos sin prohibir en Ruff: {', '.join(sin_prohibir)}"
    return True, "ninguna dependencia prohibida y prohibición activa [regla ruff: TID251]"


estandar.check(
    "CR-003", "bloqueante", "sin librerías de resolución de captcha", sin_resolucion_captcha
)

# security/CR-004 — Los selectores y URLs del portal DEBEN estar en un único módulo.
# Busca URLs de SRI en Línea y selectores literales de Playwright fuera de MODULO_SELECTORES.
PATRON_PORTAL = re.compile(
    r"srienlinea\.sri\.gob\.ec"
    r"|\.(fill|click|locator|wait_for_selector|query_selector)\(\s*[rf]?[\"']"
    r"|get_by_(text|role|label|placeholder)\("
)


def selectores_centralizados() -> Resultado:
    """Reporta archivos de src/ con selectores o URLs del portal fuera del módulo único."""
    modulo = (RAIZ / MODULO_SELECTORES).resolve()
    infractores = [
        ruta.relative_to(RAIZ).as_posix()
        for ruta in (RAIZ / "src").rglob("*.py")
        if ruta.resolve() != modulo and PATRON_PORTAL.search(ruta.read_text(encoding="utf-8"))
    ]
    if infractores:
        return False, f"selectores/URLs fuera de {MODULO_SELECTORES}: {', '.join(infractores)}"
    if not modulo.exists():
        return True, "aún no hay código del portal; el módulo se creará al implementarlo"
    return True, "centralizados"


estandar.check(
    "CR-004", "warning", "selectores y URLs del portal centralizados", selectores_centralizados
)

# security/CR-005 — Un archivo config/allowlist.<ambiente>.toml por ambiente, versionado, sin "*".
AMBIENTES = ("dev", "qa", "prod")
ARCHIVOS_LISTA_BLANCA = [f"config/allowlist.{ambiente}.toml" for ambiente in AMBIENTES]
SECCIONES_LISTA_BLANCA = {
    "cors": "allowed_origins",
    "inbound": "allowed_hosts",
    "outbound": "allowed_domains",
}


def leer_lista_blanca(archivo: str) -> dict[str, list[str]]:
    """Lee las tres listas de un archivo de lista blanca; lanza ``ValueError`` si faltan."""
    ruta = RAIZ / archivo
    if not ruta.exists():
        raise ValueError(f"falta {archivo}")
    datos = tomllib.loads(ruta.read_text(encoding="utf-8"))
    listas: dict[str, list[str]] = {}
    for seccion, clave in SECCIONES_LISTA_BLANCA.items():
        valores = datos.get(seccion, {}).get(clave)
        if not isinstance(valores, list):
            raise ValueError(f"{archivo}: falta [{seccion}] {clave}")
        listas[f"[{seccion}] {clave}"] = [str(valor) for valor in valores]
    return listas


def listas_blancas_validas() -> Resultado:
    """Verifica que cada archivo exista, tenga las tres listas y no admita comodines ni vacíos."""
    for archivo in ARCHIVOS_LISTA_BLANCA:
        try:
            listas = leer_lista_blanca(archivo)
        except ValueError as error:
            return False, str(error)
        for nombre, valores in listas.items():
            if any(not valor.strip() or valor.strip() == "*" for valor in valores):
                return False, f"{archivo}: {nombre} tiene entradas vacías o el comodín *"
        ignorado = subprocess.run(
            ["git", "check-ignore", "--quiet", archivo], cwd=RAIZ, check=False
        )
        if ignorado.returncode == 0:
            return False, f"{archivo} está ignorado por git"
    return True, "un archivo por ambiente, versionable, con las tres listas y sin comodines"


estandar.check(
    "CR-005",
    "bloqueante",
    "lista blanca por ambiente, versionada, con sus tres secciones y sin comodín",
    listas_blancas_validas,
)


# security/CR-006 — Los dominios permitidos NO DEBEN aparecer en src/ (fuente única: los archivos).
def dominios_solo_en_la_lista() -> Resultado:
    """Busca en src/ los dominios de ``[outbound] allowed_domains`` escritos en el código."""
    dominios: set[str] = set()
    for archivo in ARCHIVOS_LISTA_BLANCA:
        try:
            dominios.update(leer_lista_blanca(archivo)["[outbound] allowed_domains"])
        except ValueError as error:
            return False, str(error)
    infractores = sorted(
        {
            f"{ruta.relative_to(RAIZ).as_posix()}: {dominio}"
            for ruta in (RAIZ / "src").rglob("*.py")
            for dominio in dominios
            if dominio and dominio in ruta.read_text(encoding="utf-8")
        }
    )
    if infractores:
        return False, f"dominios escritos en el código: {', '.join(infractores)}"
    return True, "los dominios solo viven en config/allowlist.<ambiente>.toml"


estandar.check(
    "CR-006",
    "warning",
    "dominios permitidos definidos solo en la lista blanca",
    dominios_solo_en_la_lista,
)

estandar.terminar()
