---
id: TC-027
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
# TC-027 — Dado `allowed_origins` con un origen, Cuando llama a la API un origen que no figura en la lista, Entonces la respuesta no incluye cabeceras CORS

## Precondiciones

- El servidor está en ejecución con `[cors] allowed_origins = ["http://localhost:3000"]` (entorno de desarrollo, equipo local).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| origen no permitido | `http://otro.example.com` [propuesto] | No figura en `allowed_origins` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /health` con `Origin: http://otro.example.com` | La respuesta no incluye `Access-Control-Allow-Origin` |
| 2 | Aplicación consumidora | Enviar `OPTIONS /health` (preflight) con ese `Origin` | El preflight es rechazado y no se conceden cabeceras CORS |

## Resultado esperado final

Ningún origen fuera de la lista recibe permisos CORS.

## Observaciones

N/A
