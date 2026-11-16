---
id: TC-034
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-008
parent: US-002
created_by: "Patricio"
---
# TC-034 — Dado un trabajo en un estado final, Cuando se intenta cambiar su estado, Entonces el cambio se rechaza

## Precondiciones

- Sin servidor; ciclo de vida del trabajo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Estados finales | `COMPLETED`, `FAILED`, `CANCELLED` | Uno por ejecución |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Intentar pasar de cada estado final a `RUNNING` | Se rechaza y el estado no cambia |

## Resultado esperado final

Ningún estado final puede abandonarse.

## Observaciones

—
