---
id: TC-030
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Boundary
priority: Low
criterion: AC-007
parent: US-002
created_by: "Patricio"
---
# TC-030 — Dado un identificador que no es un UUID, Cuando se consulta, Entonces responde `404` `JOB_NOT_FOUND`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| job_id | `abc`, `123` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /v1/downloads/abc` | Responde `404` `JOB_NOT_FOUND` |

## Resultado esperado final

Un identificador mal formado se trata como inexistente.

## Observaciones

Decisión propuesta: no se distingue entre mal formado e inexistente; confirmar al planificar TK-005.
