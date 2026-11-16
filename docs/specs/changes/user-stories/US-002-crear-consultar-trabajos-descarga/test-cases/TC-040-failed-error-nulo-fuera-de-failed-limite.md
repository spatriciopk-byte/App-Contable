---
id: TC-040
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Low
criterion: AC-010
parent: US-002
created_by: "Patricio"
---
# TC-040 — Dado un trabajo que no está `FAILED`, Cuando se consulta, Entonces `error` es `null`

## Precondiciones

- Sin servidor.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Estados | `QUEUED`, `RUNNING`, `COMPLETED` |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Consultar el trabajo en cada estado | `error` es `null` |

## Resultado esperado final

`error` solo existe con `FAILED`.

## Observaciones

—
