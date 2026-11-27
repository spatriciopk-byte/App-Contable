---
id: TC-012
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-27
perspective: Happy Path
priority: Medium
criterion: AC-005
parent: US-015
created_by: "Patricio"
---
# TC-012 — Dado un trabajo LISTING en cola o en curso, Cuando se envía DELETE /v1/downloads/{job_id}, Entonces responde 200 y el trabajo queda CANCELLED

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.
- Un trabajo `LISTING` en QUEUED o RUNNING.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| job_id | El devuelto al subir el listado | UUID v4 |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía DELETE con el `job_id`. | Responde 200. |
| 2 | Aplicación consumidora | Consulta el trabajo. | `status` CANCELLED y `kind` LISTING. |

## Resultado esperado final

El trabajo queda CANCELLED y conserva lo ya procesado.

## Observaciones

Cancelar un trabajo ya terminado responde 409 `JOB_ALREADY_FINISHED`.
