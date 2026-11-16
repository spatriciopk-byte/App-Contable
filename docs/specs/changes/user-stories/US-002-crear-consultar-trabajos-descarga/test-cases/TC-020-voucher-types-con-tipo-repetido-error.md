---
id: TC-020
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: Medium
criterion: AC-004
parent: US-002
created_by: "Patricio"
---
# TC-020 — Dado una lista con un tipo repetido, Cuando se valida, Entonces se rechaza

## Precondiciones

- Prueba de dominio sin servidor; hoy = `2026-11-16` [propuesto] con un reloj fijo inyectado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| voucher_types | `["01","01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar `voucher_types` | Rechaza el duplicado |

## Resultado esperado final

La solicitud se rechaza.

## Observaciones

—
