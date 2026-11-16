---
id: TC-035
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-009
parent: US-002
created_by: "Patricio"
---
# TC-035 — Dado un trabajo que termina sin faltantes, Cuando se consulta, Entonces informa `COMPLETED` con `outcome` `COMPLETED` y un resumen con totales y rutas

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- El ejecutor simulado termina con 10 claves `DESCARGADO` [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Resultado del ejecutor | 10 `DESCARGADO`, 0 `FALTANTE` |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Consultar el trabajo terminado | `status` y `outcome` valen `COMPLETED` |
| 2 | Aplicación consumidora | Inspeccionar `summary` | Totales por estado de clave, lista de faltantes vacía y rutas de salida absolutas |

## Resultado esperado final

El resumen refleja el resultado del ejecutor.

## Observaciones

—
