---
id: TC-021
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
# TC-021 — Dado el servidor en ejecución, Cuando se solicita una ruta que no existe, Entonces responde `404` con `ROUTE_NOT_FOUND` en el formato único

## Precondiciones

- El servidor está en ejecución en `127.0.0.1:8765` con la configuración por defecto (entorno de desarrollo, equipo local).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| ruta | `/no-existe` | Ruta no registrada |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET http://127.0.0.1:8765/no-existe` | Responde `404` |
| 2 | Aplicación consumidora | Leer el cuerpo | Es `{"error": {"code": "ROUTE_NOT_FOUND", "message": "..."}}` |

## Resultado esperado final

Código `404` y `error.code` igual a `ROUTE_NOT_FOUND`.

## Observaciones

N/A
