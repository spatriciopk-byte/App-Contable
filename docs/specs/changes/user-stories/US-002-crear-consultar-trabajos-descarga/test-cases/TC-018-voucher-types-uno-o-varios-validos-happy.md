---
id: TC-018
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-004
parent: US-002
created_by: "Patricio"
---
# TC-018 — Dado uno o varios tipos de comprobante válidos y distintos, Cuando se envía la solicitud, Entonces se acepta y el trabajo conserva los tipos solicitados

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2026-03-01` [propuesto] |  |
| date_to | `2026-03-31` [propuesto] |  |
| voucher_types | `["01","04","07"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Aplicación consumidora | Consultar el trabajo | `voucher_types` es `["01","04","07"]` tal como llegó |

## Resultado esperado final

Responde `202` y el trabajo conserva los tipos.

## Observaciones

—
