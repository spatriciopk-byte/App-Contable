---
id: TC-003
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-002
parent: WI-003
created_by: "Patricio"
---
# TC-003 — Dado un `Host` fuera de `allowed_hosts`, Cuando llega una petición, Entonces responde 400 con `HOST_NOT_ALLOWED` en el formato único de error

## Precondiciones

- La aplicación está creada con la configuración indicada en los datos de prueba (entorno de desarrollo, equipo local).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.
- `allowed_hosts` por defecto (`127.0.0.1` y `localhost`).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `Host` no permitido | `evil.example.com` [propuesto] | No figura en la lista |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /health` con `Host: evil.example.com` | Responde `400` |
| 2 | Aplicación consumidora | Leer el cuerpo de la respuesta | Es `{"error": {"code": "HOST_NOT_ALLOWED", "message": "<español>"}}` |
| 3 | Aplicación consumidora | Buscar `evil.example.com` en el cuerpo y en los logs | No aparece (el mensaje no repite el valor recibido) |

## Resultado esperado final

El rechazo usa el formato único de error y no expone el valor recibido.

## Observaciones

Complementa TC-025 de US-001, que solo comprueba el rechazo.
