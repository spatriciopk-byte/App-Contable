---
id: TC-001
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-001
parent: US-002
created_by: "Patricio"
---
# TC-001 — Dado un cuerpo válido y ningún trabajo en curso, Cuando se envía `POST /v1/downloads`, Entonces responde `202` con un `job_id` y el trabajo queda en `QUEUED`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- No hay ningún trabajo en curso.
- Hoy = `2026-11-16` [propuesto].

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
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Responde `202` con `job_id` en formato UUID v4 |
| 2 | Aplicación consumidora | Enviar `GET /v1/downloads/{job_id}` con el `job_id` recibido | `status` es `QUEUED` y `started_at` es `null` |

## Resultado esperado final

El trabajo existe en memoria con estado `QUEUED` y la respuesta del POST solo trae su `job_id`.

## Observaciones

El detalle de campos del GET lo cubre AC-006.
