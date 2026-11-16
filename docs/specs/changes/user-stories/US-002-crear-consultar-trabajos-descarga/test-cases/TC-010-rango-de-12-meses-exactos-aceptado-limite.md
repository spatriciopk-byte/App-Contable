---
id: TC-010
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-002
parent: US-002
created_by: "Patricio"
---
# TC-010 — Dado un rango de exactamente 12 meses calendario, Cuando se valida el período, Entonces se acepta

## Precondiciones

- Prueba de dominio sin servidor; hoy = `2026-11-16` [propuesto] con un reloj fijo inyectado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| date_from | `2025-12-01` [propuesto] |  |
| date_to | `2026-11-16` [propuesto] | Termina hoy |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar el período | Acepta: abarca de diciembre 2025 a noviembre 2026, 12 meses |

## Resultado esperado final

El período con 12 meses calendario se acepta.

## Observaciones

El ejemplo `2026-01-01` a `2026-12-31` de MD-001 queda rechazado hoy por mes futuro (AC-014); por eso se usa un rango que termina hoy.
