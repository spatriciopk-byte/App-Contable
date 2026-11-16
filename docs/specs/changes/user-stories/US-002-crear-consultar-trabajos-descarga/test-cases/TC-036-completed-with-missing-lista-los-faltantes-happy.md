---
id: TC-036
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-009
parent: US-002
created_by: "Patricio"
---
# TC-036 — Dado un trabajo que termina con claves `FALTANTE`, Cuando se consulta, Entonces informa `outcome` `COMPLETED_WITH_MISSING` y los faltantes

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- El ejecutor simulado termina con 8 `DESCARGADO` y 2 `FALTANTE` [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Resultado del ejecutor | 8 `DESCARGADO`, 2 `FALTANTE` |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Consultar el trabajo | `outcome` es `COMPLETED_WITH_MISSING` |
| 2 | Aplicación consumidora | Inspeccionar `summary` | Lista las 2 claves faltantes con su motivo |

## Resultado esperado final

El resumen enumera las claves no descargadas.

## Observaciones

—
