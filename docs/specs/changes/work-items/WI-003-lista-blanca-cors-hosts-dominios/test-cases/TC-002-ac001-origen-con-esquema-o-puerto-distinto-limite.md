---
id: TC-002
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Boundary
priority: High
criterion: AC-001
parent: WI-003
created_by: "Patricio"
---
# TC-002 — Dado `allowed_origins` con un origen, Cuando llama un origen con otro esquema o puerto, Entonces no recibe cabeceras CORS

## Precondiciones

- La aplicación está creada con la configuración indicada en los datos de prueba (entorno de desarrollo, equipo local).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `allowed_origins` | `["http://localhost:3000"]` [propuesto] | Origen listado |
| esquema distinto | `https://localhost:3000` | No coincide |
| puerto distinto | `http://localhost:3001` | No coincide |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /health` con `Origin: https://localhost:3000` | La respuesta no incluye `Access-Control-Allow-Origin` |
| 2 | Aplicación consumidora | Enviar `GET /health` con `Origin: http://localhost:3001` | La respuesta no incluye `Access-Control-Allow-Origin` |

## Resultado esperado final

La coincidencia de orígenes es exacta (esquema, host y puerto).

## Observaciones

Datos propuestos; el criterio no fija valores concretos.
