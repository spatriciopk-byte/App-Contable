---
id: TC-030
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-001
parent: US-001
created_by: "Patricio"
---
# TC-030 — Dado un host vacío o un puerto fuera de rango, Cuando se intenta arrancar el servidor, Entonces termina con código 1 y un mensaje en español que nombra la variable

## Precondiciones

- El servidor no está en ejecución (entorno de desarrollo, equipo local).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_HOST` | vacío | Host inválido |
| `SRI_DESCARGAS_PORT` | `70000` [propuesto] | Fuera de 1 a 65535 |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar con `SRI_DESCARGAS_HOST` vacío | Termina con código 1 y un mensaje en español que nombra `SRI_DESCARGAS_HOST`; no inicia el servidor |
| 2 | Sistema | Arrancar con `SRI_DESCARGAS_PORT=70000` | Termina con código 1 y un mensaje en español que nombra `SRI_DESCARGAS_PORT`; no inicia el servidor |

## Resultado esperado final

Un valor inválido de host o puerto impide el arranque.

## Observaciones

N/A
