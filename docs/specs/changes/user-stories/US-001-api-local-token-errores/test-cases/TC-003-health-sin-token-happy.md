---
id: TC-003
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-002
parent: US-001
created_by: "Patricio"
---
# TC-003 — Dado el servidor en ejecución, Cuando se consulta `GET /health` sin cabecera `Authorization`, Entonces responde `200` con la versión y el estado del servicio

## Precondiciones

- El servidor está en ejecución en `127.0.0.1:8765` con la configuración por defecto (entorno de desarrollo, equipo local).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| cabecera Authorization | (ausente) | El endpoint es público |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET http://127.0.0.1:8765/health` sin `Authorization` | Responde `200` |
| 2 | Aplicación consumidora | Leer el cuerpo de la respuesta | Es `{"status": "ok", "version": "0.1.0"}` |

## Resultado esperado final

Código `200` y cuerpo con `status` igual a `ok` y `version` igual a la del paquete (`0.1.0`).

## Observaciones

N/A
