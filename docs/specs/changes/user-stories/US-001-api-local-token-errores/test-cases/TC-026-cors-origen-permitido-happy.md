---
id: TC-026
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-001
parent: US-001
created_by: "Patricio"
---
# TC-026 — Dado `allowed_origins` con un origen, Cuando una página de ese origen llama a la API, Entonces la respuesta incluye las cabeceras CORS para ese origen

## Precondiciones

- El servidor está en ejecución con `[cors] allowed_origins = ["http://localhost:3000"]` (entorno de desarrollo, equipo local).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| origen permitido | `http://localhost:3000` [propuesto] | Figura en `allowed_origins` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /health` con `Origin: http://localhost:3000` | Responde `200` con `Access-Control-Allow-Origin: http://localhost:3000` |
| 2 | Aplicación consumidora | Enviar `OPTIONS /health` (preflight) con el mismo `Origin` | Responde con las cabeceras CORS del origen permitido |

## Resultado esperado final

La API responde con CORS solo a ese origen y nunca con `*`.

## Observaciones

N/A
