---
id: TC-038
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Boundary
priority: Low
criterion: AC-009
parent: US-002
created_by: "Patricio"
---
# TC-038 — Dado un trabajo que no está `COMPLETED`, Cuando se consulta, Entonces `outcome` es `null`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Estados | `QUEUED`, `RUNNING`, `FAILED` |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Consultar el trabajo en cada estado | `outcome` es `null` |

## Resultado esperado final

`outcome` solo existe con `COMPLETED`.

## Observaciones

—
