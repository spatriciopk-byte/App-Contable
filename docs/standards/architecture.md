---
name: Estándares de arquitectura
domain: architecture
status: Active
last_update: 2026-11-13
source_adrs: [ADR-002]
tags: [arquitectura, hexagonal, capas, dependencias, import-linter, ruff]
---

# Estándares de arquitectura

Reglas de estructura y dependencias del código de producción en
[`src/sri_descargas/`](../../src/sri_descargas/__init__.py). La configuración de las herramientas vive en
[`pyproject.toml`](../../pyproject.toml).

Comando de verificación (desde la raíz del repositorio):

```powershell
.venv\Scripts\python.exe scripts\arch\verify.py architecture
```

## Dominio aislado
**ID:** dominio-aislado
**Estado:** Active

La capa `sri_descargas.domain` contiene solo las reglas del negocio tributario (clave de acceso,
comprobante, períodos). **NO DEBE** importar de `application`, `infrastructure` ni `interfaces`, y **NO
DEBE** importar librerías de terceros (`httpx`, `lxml`, `playwright` ni ninguna otra): solo la biblioteca
estándar de Python. Las capas externas **DEBERÍAN** depender solo hacia adentro
(`interfaces` → `infrastructure` → `application` → `domain`). Al añadir una dependencia de producción
nueva, **DEBE** agregarse a `forbidden_modules` del contrato `dominio-aislado` de import-linter.

### Excepciones
Ninguna.

## Código de producción independiente de las pruebas
**ID:** src-sin-pruebas
**Estado:** Active

Ningún módulo de `src/` **DEBE** importar de `tests/`, incluidos los laboratorios de
[`tests/laboratorios/`](../../tests/laboratorios/README.md). Lo aprendido en un laboratorio se reescribe
en `src/` con pruebas. La prohibición se aplica con la regla `TID251` (banned-api) de Ruff.

### Excepciones
Ninguna.

## Criterios de cumplimiento

| ID | Requisito | Descripción | Automatizable | Enfoque | Verificación |
|----|-----------|-------------|---------------|---------|--------------|
| CR-001 | dominio-aislado | `sri_descargas.domain` **NO DEBE** importar de otras capas ni de librerías de terceros (0 importaciones prohibidas) | yes | bloqueante | [checks/architecture.py](../../scripts/arch/checks/architecture.py) |
| CR-002 | src-sin-pruebas | Ningún módulo de `src/` **DEBE** importar de `tests/` (regla Ruff `TID251` activa con `tests` prohibido) | yes | bloqueante | [checks/architecture.py](../../scripts/arch/checks/architecture.py) |

## Referencias

- [ADR-002: Arquitectura hexagonal (puertos y adaptadores)](../adr/ADR-002-arquitectura-hexagonal.md) — origen de `CR-001` y `CR-002`.
- [Estándares de pruebas](testing.md) — `testing/CR-012` cubre el caso particular de los laboratorios.
- [Runner de validaciones de arquitectura](../../scripts/arch/README.md)
- [import-linter](https://import-linter.readthedocs.io/) · [Ruff — banned-api](https://docs.astral.sh/ruff/rules/banned-api/)
