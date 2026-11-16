---
id: TC-029
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-007
parent: US-002
created_by: "Patricio"
---
# TC-029 — Dado un `job_id` que no existe, Cuando se consulta, Entonces responde `404` `JOB_NOT_FOUND`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- No existe ningún trabajo con ese identificador.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| job_id | `3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34` [propuesto] | UUID v4 bien formado |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /v1/downloads/{job_id}` | Responde `404` con `code = JOB_NOT_FOUND` y mensaje en español |

## Resultado esperado final

El error usa el formato uniforme de errores.

## Observaciones

—
