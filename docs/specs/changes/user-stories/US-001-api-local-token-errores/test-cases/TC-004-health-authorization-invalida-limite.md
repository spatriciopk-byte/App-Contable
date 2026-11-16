---
id: TC-004
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-002
parent: US-001
created_by: "Patricio"
---
# TC-004 — Dado el servidor en ejecución, Cuando se consulta `GET /health` con una cabecera `Authorization` inválida, Entonces la ignora y responde `200`

## Precondiciones

- El servidor está en ejecución en `127.0.0.1:8765` con la configuración por defecto (entorno de desarrollo, equipo local).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Authorization | `Basic abc` | Esquema que no es Bearer |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET http://127.0.0.1:8765/health` con `Authorization: Basic abc` | Responde `200`, sin error de autenticación |

## Resultado esperado final

`/health` no exige ni valida el token: responde `200` con el mismo cuerpo.

## Observaciones

N/A
