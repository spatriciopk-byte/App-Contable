---
id: TC-051
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-014
parent: US-002
created_by: "Patricio"
---
# TC-051 — Dado un `date_to` igual a hoy, Cuando se crea el trabajo, Entonces no se recorta

## Precondiciones

- Prueba de dominio sin servidor; hoy = `2026-11-16` [propuesto] con un reloj fijo inyectado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| date_from | `2026-11-01` [propuesto] |  |
| date_to | `2026-11-16` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Resolver el rango efectivo | `effective_date_to` es `2026-11-16` |

## Resultado esperado final

El rango efectivo coincide con el solicitado.

## Observaciones

—
