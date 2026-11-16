---
id: TC-032
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-008
parent: US-002
created_by: "Patricio"
---
# TC-032 — Dado un trabajo `RUNNING`, Cuando pide captcha y la persona lo resuelve, Entonces pasa a `AWAITING_CAPTCHA` y vuelve a `RUNNING`

## Precondiciones

- Sin servidor; ciclo de vida del trabajo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Estados | `RUNNING`, `AWAITING_CAPTCHA`, `RUNNING` | En ese orden |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Ejecutor | Solicitar captcha | `AWAITING_CAPTCHA` |
| 2 | Ejecutor | Reanudar | `RUNNING` |

## Resultado esperado final

El trabajo sigue en curso.

## Observaciones

—
