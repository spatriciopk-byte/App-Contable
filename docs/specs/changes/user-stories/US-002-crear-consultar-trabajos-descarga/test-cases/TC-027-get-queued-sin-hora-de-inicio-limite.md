---
id: TC-027
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-006
parent: US-002
created_by: "Patricio"
---
# TC-027 — Dado un trabajo recién creado en `QUEUED`, Cuando se consulta, Entonces `started_at` es `null` y el progreso está en cero

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Trabajo en `QUEUED`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| job_id | UUID del trabajo |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /v1/downloads/{job_id}` | `started_at` es `null`, `downloaded` y `percentage` valen 0 y `estimated_remaining_seconds` es `null` |

## Resultado esperado final

El trabajo informa que aún no inició.

## Observaciones

—
