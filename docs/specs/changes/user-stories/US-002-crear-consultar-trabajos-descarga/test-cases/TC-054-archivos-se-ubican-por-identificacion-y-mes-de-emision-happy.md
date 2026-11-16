---
id: TC-054
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-015
parent: US-002
created_by: "Patricio"
---
# TC-054 — Dado un comprobante emitido en un mes, Cuando se resuelve su ruta, Entonces va en `<destino>\<identificación>\<AAAA-MM>\`

## Precondiciones

- Carpeta de destino configurada.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Destino | `C:\Salida` [propuesto] |  |
| Identificación | `1710034065` [propuesto] |  |
| Emisión | `2026-03-14` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Resolver la carpeta del comprobante | `C:\Salida\1710034065\2026-03\` |

## Resultado esperado final

La ruta usa el mes de emisión.

## Observaciones

Las subcarpetas `xml`, `pdf` y `listados` las crea la descarga real.
