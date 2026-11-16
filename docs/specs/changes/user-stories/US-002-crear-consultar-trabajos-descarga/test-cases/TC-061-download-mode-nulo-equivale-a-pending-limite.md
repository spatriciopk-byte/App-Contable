---
id: TC-061
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Low
criterion: AC-016
parent: US-002
created_by: "Patricio"
---
# TC-061 — Dado `download_mode` igual a `null`, Cuando se valida, Entonces se trata como `PENDING`

## Precondiciones

- Sin servidor.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| download_mode | `null` |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar | Resuelve a `PENDING` |

## Resultado esperado final

El trabajo informa `PENDING`.

## Observaciones

—
