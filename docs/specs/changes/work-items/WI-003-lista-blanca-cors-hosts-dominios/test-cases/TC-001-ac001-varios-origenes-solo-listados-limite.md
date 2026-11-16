---
id: TC-001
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
# TC-001 — Dado `allowed_origins` con dos orígenes, Cuando llaman esos dos y un tercero, Entonces solo los dos listados reciben cabeceras CORS

## Precondiciones

- La aplicación está creada con la configuración indicada en los datos de prueba (entorno de desarrollo, equipo local).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `allowed_origins` | `["http://localhost:3000", "http://localhost:4000"]` [propuesto] | Dos orígenes |
| origen no listado | `http://localhost:5000` [propuesto] | Tercer origen |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET /health` con `Origin: http://localhost:3000` | La respuesta lleva `Access-Control-Allow-Origin: http://localhost:3000` |
| 2 | Aplicación consumidora | Repetir con `Origin: http://localhost:4000` | La respuesta lleva `Access-Control-Allow-Origin: http://localhost:4000` |
| 3 | Aplicación consumidora | Repetir con `Origin: http://localhost:5000` | La respuesta no incluye `Access-Control-Allow-Origin` |

## Resultado esperado final

Cada origen listado recibe CORS solo para sí mismo; el que no figura no recibe nada.

## Observaciones

No repite TC-025 a TC-031 de US-001: cubre lo específico de WI-003.
