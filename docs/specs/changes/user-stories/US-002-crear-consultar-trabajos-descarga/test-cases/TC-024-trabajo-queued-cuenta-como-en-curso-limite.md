---
id: TC-024
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-005
parent: US-002
created_by: "Patricio"
---
# TC-024 — Dado un trabajo en `QUEUED`, Cuando se envía otro POST, Entonces responde `409` porque aún no terminó

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Existe un trabajo en `QUEUED`.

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
| 2 | Aplicación consumidora | Leer `error.details.active_job.status` | Es `QUEUED` |

## Resultado esperado final

Responde `409` `JOB_IN_PROGRESS`.

## Observaciones

Los estados `QUEUED`, `RUNNING` y `AWAITING_CAPTCHA` ocupan el turno.
