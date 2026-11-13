r"""Runner de las validaciones de arquitectura (fitness functions).

Ejecuta los chequeos de ``scripts/arch/checks/<slug>.py``, un archivo por estándar de
``docs/standards/``. Sin argumentos ejecuta todos; con uno o más slugs, solo esos estándares.
Descubre los chequeos por convención: no hay que editarlo al añadir uno nuevo.

Uso (desde la raíz del repositorio):
    .venv\\Scripts\\python.exe scripts\\arch\\verify.py              # todos
    .venv\\Scripts\\python.exe scripts\\arch\\verify.py security     # solo un estándar

Sale con código 0 salvo que algún criterio bloqueante falle (los WARN no cambian el código).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

CARPETA_CHECKS = Path(__file__).resolve().parent / "checks"


def main() -> int:
    """Ejecuta los chequeos seleccionados e imprime el resumen.

    Returns:
        Código de salida del proceso.
    """
    # Forzar UTF-8 en la consola de Windows para mostrar tildes
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]

    disponibles = sorted(ruta.stem for ruta in CARPETA_CHECKS.glob("*.py"))
    seleccion = sys.argv[1:] or disponibles
    desconocidos = [slug for slug in seleccion if slug not in disponibles]
    if desconocidos:
        print(f"Estándar sin chequeos registrados: {', '.join(desconocidos)}")
        print(f"Disponibles: {', '.join(disponibles)}")
        return 2

    totales = {"PASS": 0, "WARN": 0, "FAIL": 0}
    codigo_salida = 0
    entorno = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    for slug in seleccion:
        print(f"\n== {slug} ==")
        proceso = subprocess.run(
            [sys.executable, str(CARPETA_CHECKS / f"{slug}.py")],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=entorno,
            check=False,
        )
        salida = proceso.stdout + proceso.stderr
        print(salida.rstrip())
        for linea in salida.splitlines():
            estado = linea.split(" ", 1)[0]
            if estado in totales:
                totales[estado] += 1
        if proceso.returncode != 0:
            codigo_salida = 1

    veredicto = "FALLA" if codigo_salida else "OK"
    print(
        f"\nResumen: {totales['PASS']} PASS · {totales['WARN']} WARN · "
        f"{totales['FAIL']} FAIL → {veredicto}"
    )
    return codigo_salida


if __name__ == "__main__":
    sys.exit(main())
