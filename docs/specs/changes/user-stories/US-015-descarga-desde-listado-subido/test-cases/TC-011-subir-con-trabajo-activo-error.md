---
id: TC-011
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-27
perspective: Error
priority: High
criterion: AC-005
parent: US-015
created_by: "Patricio"
---
# TC-011 — Dado un trabajo activo, Cuando se sube otro listado, Entonces responde 409 JOB_IN_PROGRESS con el avance del trabajo activo

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.
- Un trabajo `LISTING` en QUEUED o RUNNING.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | Segundo listado válido [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía un segundo listado. | Responde 409. |
| 2 | Sistema | Comprueba el turno único. | `error.code` = `JOB_IN_PROGRESS` y `error.details.active_job` trae el `job_id` y el avance. |

## Resultado esperado final

Respuesta 409; no se crea otro trabajo y el primero sigue su curso.

## Observaciones

El turno único se comparte con POST /v1/downloads y el reintento.
