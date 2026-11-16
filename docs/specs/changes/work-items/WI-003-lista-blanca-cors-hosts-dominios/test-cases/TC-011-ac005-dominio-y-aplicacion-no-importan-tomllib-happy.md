---
id: TC-011
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-005
parent: WI-003
created_by: "Patricio"
---
# TC-011 — Dado el código de `src/`, Cuando se buscan las importaciones de `tomllib`, Entonces solo aparecen en `infrastructure/config`

## Precondiciones

- Repositorio con el código de `src/sri_descargas/`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| módulo | `tomllib` | Lectura del TOML |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Buscar `tomllib` en `domain/` y `application/` | 0 coincidencias |
| 2 | Sistema | Comprobar que `application/ports/` contiene el puerto de lectura de la lista | El puerto existe y no importa el adaptador |
| 3 | Sistema | Ejecutar `lint-imports` | El contrato de capas se mantiene |

## Resultado esperado final

La lectura del TOML queda aislada en el adaptador de infraestructura.

## Observaciones

Prueba estática.
