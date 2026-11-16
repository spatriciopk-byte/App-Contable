---
id: TC-022
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Error
priority: Medium
criterion: AC-011
parent: US-001
created_by: "Patricio"
---
# TC-022 — Dado el servidor en ejecución, Cuando se usa un método HTTP no permitido en una ruta existente, Entonces responde `405` con `METHOD_NOT_ALLOWED` en el formato único

## Precondiciones

- El servidor está en ejecución en `127.0.0.1:8765` con la configuración por defecto (entorno de desarrollo, equipo local).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| petición | `POST /health` | `/health` solo admite `GET` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST http://127.0.0.1:8765/health` | Responde `405` |
| 2 | Aplicación consumidora | Leer el cuerpo | Trae `error.code` igual a `METHOD_NOT_ALLOWED` |

## Resultado esperado final

Código `405` y `error.code` igual a `METHOD_NOT_ALLOWED`.

## Observaciones

N/A
