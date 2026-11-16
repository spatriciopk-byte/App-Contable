---
id: TC-022
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-005
parent: US-002
created_by: "Patricio"
---
# TC-022 — Dado un trabajo `RUNNING`, Cuando se envía otro `POST /v1/downloads`, Entonces responde `409` `JOB_IN_PROGRESS` y no crea otro trabajo

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Hay un trabajo en estado `RUNNING` (ejecutor simulado detenido a mitad).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2026-03-01` [propuesto] |  |
| date_to | `2026-03-31` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Sistema | Contar los trabajos registrados | Sigue habiendo uno solo |

## Resultado esperado final

Responde `409` con `code = JOB_IN_PROGRESS`; no se crea otro trabajo.

## Observaciones

—
