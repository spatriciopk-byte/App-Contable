---
id: TC-033
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: Medium
criterion: AC-008
parent: US-002
created_by: "Patricio"
---
# TC-033 — Dado un trabajo `RUNNING`, Cuando el ejecutor falla, Entonces pasa a `FAILED`

## Precondiciones

- Sin servidor; ciclo de vida del trabajo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Estados | `RUNNING`, `FAILED` |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Ejecutor | Reportar un fallo | El trabajo queda `FAILED` con `finished_at` |

## Resultado esperado final

El trabajo queda `FAILED`.

## Observaciones

`CANCELLED` se alcanza con US-003; aquí solo se valida que sea un estado final (caso siguiente).
