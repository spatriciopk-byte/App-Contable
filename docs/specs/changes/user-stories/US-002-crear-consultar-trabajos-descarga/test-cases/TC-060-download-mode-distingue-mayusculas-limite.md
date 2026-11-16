---
id: TC-060
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-016
parent: US-002
created_by: "Patricio"
---
# TC-060 — Dado `pending` o `Pending`, Cuando se valida, Entonces se rechaza porque se distingue mayúsculas

## Precondiciones

- Sin servidor.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| download_mode | `pending`, `Pending` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar cada valor | Se rechazan |

## Resultado esperado final

Solo los tres valores exactos son válidos.

## Observaciones

—
