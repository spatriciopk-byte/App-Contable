---
id: TC-028
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-006
parent: US-002
created_by: "Patricio"
---
# TC-028 — Dado un trabajo con menos de 5 claves procesadas, Cuando se consulta, Entonces el tiempo restante estimado es `null`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- El contrato propone estimar desde 5 claves procesadas (MD-003) [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Claves procesadas | 4 y luego 5 |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Consultar con 4 claves procesadas | `estimated_remaining_seconds` es `null` |
| 2 | Sistema | Consultar con 5 claves procesadas | Es un entero mayor o igual a 0 |

## Resultado esperado final

La estimación aparece al llegar al umbral.

## Observaciones

El umbral de 5 es propuesta del contrato técnico; ajustar el caso si se cambia al planificar.
