---
id: TC-029
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-001
parent: US-001
created_by: "Patricio"
---
# TC-029 — Dado `SRI_DESCARGAS_HOST` y `SRI_DESCARGAS_PORT` definidos, Cuando arranca el servidor, Entonces escucha en ese host y puerto

## Precondiciones

- No hay `.env` previo; las variables se definen en el entorno del proceso (entorno de desarrollo, equipo local).
- `allowed_hosts` incluye el host elegido.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_HOST` | `localhost` [propuesto] | Figura en `allowed_hosts` |
| `SRI_DESCARGAS_PORT` | `8800` [propuesto] | Puerto libre |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar el servidor con las dos variables definidas | Escucha en `localhost:8800` |
| 2 | Aplicación consumidora | Enviar `GET http://localhost:8800/health` | Responde `200` |

## Resultado esperado final

El host y el puerto de escucha se toman del entorno.

## Observaciones

La precedencia completa (argumento, entorno, `.env`) la cubren los casos de WI-002.
