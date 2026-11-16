---
id: TC-004
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-002
parent: WI-003
created_by: "Patricio"
---
# TC-004 — Dado `allowed_hosts` con `localhost`, Cuando llega un `Host` con puerto, Entonces la petición se atiende

## Precondiciones

- La aplicación está creada con la configuración indicada en los datos de prueba (entorno de desarrollo, equipo local).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.
- `allowed_hosts` por defecto (`127.0.0.1` y `localhost`).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `Host` | `localhost:8765` y `127.0.0.1:8765` | Con puerto |
| `Host` con otro nombre | `localhost.evil.example.com` [propuesto] | Sufijo engañoso |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /health` con `Host: localhost:8765` | Responde `200` |
| 2 | Aplicación consumidora | Enviar `GET /health` con `Host: 127.0.0.1:8765` | Responde `200` |
| 3 | Aplicación consumidora | Enviar `GET /health` con `Host: localhost.evil.example.com` | Responde `400` con `HOST_NOT_ALLOWED` |

## Resultado esperado final

El puerto no cuenta para la coincidencia, pero el nombre debe ser exacto.

## Observaciones

Datos propuestos; el criterio no fija valores concretos.
