---
id: TC-028
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Boundary
priority: High
criterion: AC-001
parent: US-001
created_by: "Patricio"
---
# TC-028 — Dado `allowed_origins` vacío, Cuando llama a la API cualquier origen, Entonces ninguno recibe cabeceras CORS

## Precondiciones

- El servidor está en ejecución con `[cors] allowed_origins = []` (entorno de desarrollo, equipo local).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| origen | `http://localhost:3000` [propuesto] | Cualquier origen |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /health` con `Origin: http://localhost:3000` | La respuesta no incluye `Access-Control-Allow-Origin` |
| 2 | Aplicación consumidora | Enviar `GET /health` sin `Origin` | Responde `200` con normalidad |

## Resultado esperado final

Una lista de orígenes vacía no permite ningún origen.

## Observaciones

N/A
