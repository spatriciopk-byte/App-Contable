---
id: TC-026
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-006
parent: US-002
created_by: "Patricio"
---
# TC-026 — Dado un trabajo `RUNNING`, Cuando se consulta `GET /v1/downloads/{job_id}`, Entonces informa estado, paso, mes y día, progreso, hora de inicio, tiempos y rango efectivo

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Trabajo `RUNNING` con descargados 87 de 412 [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| job_id | UUID del trabajo |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /v1/downloads/{job_id}` | Responde `200` |
| 2 | Aplicación consumidora | Inspeccionar el cuerpo | Trae `status`, `progress.step`, `current_month`, `current_day`, `downloaded`, `total`, `remaining`, `percentage`, `started_at`, `elapsed_seconds`, `estimated_remaining_seconds`, `effective_date_from` y `effective_date_to` |

## Resultado esperado final

La respuesta contiene todos los datos; `remaining` es `total` menos `downloaded` y `percentage` vale 21.

## Observaciones

—
