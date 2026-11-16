---
id: TC-021
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Low
criterion: AC-004
parent: US-002
created_by: "Patricio"
---
# TC-021 — Dado los seis códigos del catálogo en una sola solicitud, Cuando se valida, Entonces se acepta

## Precondiciones

- Prueba de dominio sin servidor; hoy = `2026-11-16` [propuesto] con un reloj fijo inyectado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| voucher_types | `["01","03","04","05","06","07"]` [propuesto] | Catálogo de la sección 1.3 del SRS |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar `voucher_types` | Acepta los seis |

## Resultado esperado final

La solicitud es válida.

## Observaciones

—
