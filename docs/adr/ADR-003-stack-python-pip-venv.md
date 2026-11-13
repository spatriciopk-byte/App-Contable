---
id: ADR-003
status: Accepted
last_update: 2026-11-13
deciders: [Patricio (dueño del producto)]
tags: [python, pip, venv, pyproject, setuptools, dependencias]
supersedes: null
superseded_by: null
emits: [devops/CR-001, devops/CR-002]
---

# ADR-003: Stack Python 3.12 con pip, venv y pyproject.toml

## Contexto

El motor se distribuirá como ejecutable para Windows y usa Playwright, httpx y lxml. Hace falta fijar la
versión del lenguaje, el gestor de entornos y dependencias y la forma de congelar versiones para que el
ejecutable sea reproducible.

Drivers y restricciones:

- **Compatibilidad del empaquetado**: los empaquetadores (PyInstaller/Nuitka) y Playwright suelen tardar
  en soportar la versión más nueva de Python.
- **Simplicidad**: el dueño del producto prefiere herramientas estándar, sin herramientas adicionales.
- **Restricción del negocio**: cero herramientas pagadas.
- **Reproducibilidad**: las versiones exactas probadas deben quedar registradas.

## Decisión

- **Python 3.12** (`requires-python = ">=3.12,<3.13"`).
- **pip + venv**, con el entorno virtual en `.venv` en la raíz del repositorio.
- [`pyproject.toml`](../../pyproject.toml) (PEP 621, backend setuptools) como **fuente de dependencias con
  rangos**; el paquete se instala en modo editable (`pip install -e ".[dev]"`).
- **Versiones exactas congeladas** en [`requirements.txt`](../../requirements.txt) (producción) y
  [`requirements-dev.txt`](../../requirements-dev.txt) (desarrollo).

## Alternativas consideradas

- **uv**: mucho más rápido y con lockfile nativo, pero es una herramienta adicional que el dueño del
  producto no quiso adoptar. Descartada.
- **Poetry**: lockfile y gestión integrada, pero otra herramienta y otro formato que aprender y mantener.
  Descartada.
- **Python 3.13**: más reciente, pero PyInstaller/Nuitka y Playwright pueden ir detrás en soporte.
  Descartada por ahora.

## Consecuencias

### Positivas

- Solo herramientas estándar y gratuitas incluidas con Python.
- `pyproject.toml` centraliza metadatos, dependencias y configuración de herramientas (pytest, Ruff,
  mypy, cobertura).
- Los `requirements*.txt` congelados permiten reconstruir exactamente el entorno del ejecutable.

### Negativas / trade-offs

- Sin lockfile con hashes ni resolución automática: congelar y actualizar los `requirements*.txt` es un
  paso manual que debe mantenerse sincronizado con los rangos de `pyproject.toml`.
- Instalaciones más lentas que con uv.
- Migrar a 3.13 o superior requerirá un ADR nuevo cuando el empaquetado lo soporte.

## Referencias

- [ADR-002: Arquitectura hexagonal (puertos y adaptadores)](ADR-002-arquitectura-hexagonal.md)
- [Arquitectura de la solución](../propuestas/arquitectura-solucion.md)
- [PEP 621 — Metadatos del proyecto en pyproject.toml](https://peps.python.org/pep-0621/)
- [venv — Creación de entornos virtuales](https://docs.python.org/3.12/library/venv.html)
