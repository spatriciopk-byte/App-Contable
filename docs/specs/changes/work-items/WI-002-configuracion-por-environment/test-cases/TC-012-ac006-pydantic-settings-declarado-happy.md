---
id: TC-012
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-006
parent: WI-002
created_by: "Patricio"
---
# TC-012 — Dado el proyecto, Cuando se revisan los archivos de dependencias, Entonces `pydantic-settings` figura en los tres

## Precondiciones

- Repositorio clonado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| archivos | `pyproject.toml`, `requirements.txt`, `requirements-dev.txt` | |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Buscar `pydantic-settings` en `pyproject.toml` | Declarado con un rango de versiones |
| 2 | Sistema | Buscar `pydantic-settings` en `requirements.txt` y `requirements-dev.txt` | Declarado con versión congelada en ambos |

## Resultado esperado final

La dependencia está declarada de forma consistente.

## Observaciones

N/A
