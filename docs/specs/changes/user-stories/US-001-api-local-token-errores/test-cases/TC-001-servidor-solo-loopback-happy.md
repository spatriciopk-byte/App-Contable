---
id: TC-001
type: test-case
status: Ready
test_type: [Integration, E2E]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-001
parent: US-001
created_by: "Patricio"
---
# TC-001 — Dado el servidor arrancado con la configuración por defecto, Cuando se consulta `GET /health` usando `127.0.0.1`, Entonces responde `200` y el servidor está enlazado solo a `127.0.0.1`

## Precondiciones

- El servidor está en ejecución en `127.0.0.1:8765` con la configuración por defecto (entorno de desarrollo, equipo local).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| host | 127.0.0.1 | Dirección de escucha; no es configurable |
| puerto | 8765 | Valor por defecto |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET http://127.0.0.1:8765/health` | Responde `200` con `{"status": "ok", ...}` |
| 2 | Sistema | Revisar la dirección de enlace del proceso (`uvicorn` recibe `host=127.0.0.1`) | El host es `127.0.0.1`; nunca `0.0.0.0` |

## Resultado esperado final

El servicio responde en `127.0.0.1:8765` y está enlazado únicamente a la dirección local.

## Observaciones

N/A
