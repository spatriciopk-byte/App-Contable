---
id: TC-055
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-015
parent: US-002
created_by: "Patricio"
---
# TC-055 — Dado comprobantes emitidos el último y el primer día de meses consecutivos, Cuando se resuelven sus rutas, Entonces cada uno va a su mes

## Precondiciones

- Carpeta de destino configurada.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Emisión | `2026-01-31` y `2026-02-01` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Resolver cada ruta | `...\2026-01\` y `...\2026-02\` |

## Resultado esperado final

El mes de emisión decide la carpeta.

## Observaciones

—
