---
id: TC-047
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-013
parent: US-002
created_by: "Patricio"
---
# TC-047 — Dado una carpeta que no existe, Cuando arranca el servidor, Entonces la crea y arranca

## Precondiciones

- La ruta de destino no existe pero su carpeta padre sí.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Destino | `<tmp>\salida\nueva` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar el servidor | Crea la carpeta y arranca |

## Resultado esperado final

Ambas carpetas existen tras arrancar.

## Observaciones

—
