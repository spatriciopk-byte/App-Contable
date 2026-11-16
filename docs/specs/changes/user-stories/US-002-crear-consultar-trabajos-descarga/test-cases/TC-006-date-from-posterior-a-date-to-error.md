---
id: TC-006
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: Medium
criterion: AC-002
parent: US-002
created_by: "Patricio"
---
# TC-006 — Dado un `date_from` posterior a `date_to`, Cuando se valida el período, Entonces se rechaza con `INVALID_PARAMETERS`

## Precondiciones

- Prueba de dominio sin servidor; hoy = `2026-11-16` [propuesto] con un reloj fijo inyectado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| date_from | `2026-02-01` [propuesto] |  |
| date_to | `2026-01-31` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar el período | Rechaza en la regla 2 |

## Resultado esperado final

El período se rechaza.

## Observaciones

—
