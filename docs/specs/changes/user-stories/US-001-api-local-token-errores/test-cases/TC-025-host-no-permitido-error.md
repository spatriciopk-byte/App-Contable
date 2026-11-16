---
id: TC-025
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-001
parent: US-001
created_by: "Patricio"
---
# TC-025 — Dado el servidor con `allowed_hosts` por defecto, Cuando llega una petición con una cabecera `Host` que no figura en la lista, Entonces el servidor la rechaza con un error

## Precondiciones

- El servidor está en ejecución con `config/allowlist.toml` por defecto (`allowed_hosts`: `127.0.0.1` y `localhost`) (entorno de desarrollo, equipo local).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `Host` no permitido | `evil.example.com` [propuesto] | No figura en `allowed_hosts` |
| `Host` permitido | `localhost:8765` | Figura en `allowed_hosts` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /health` con la cabecera `Host: evil.example.com` | Responde `400` y no atiende la petición |
| 2 | Aplicación consumidora | Enviar `GET /health` con la cabecera `Host: localhost:8765` | Responde `200` |

## Resultado esperado final

Solo las peticiones con un `Host` de la lista blanca son atendidas.

## Observaciones

El código de error exacto lo fija el contrato técnico al implementar WI-003; el criterio es el rechazo con error.
