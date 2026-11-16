---
id: TC-019
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-010
parent: US-001
created_by: "Patricio"
---
# TC-019 — Dado un puerto indicado por `--port` o por `SRI_DESCARGAS_PORT`, Cuando se resuelve la configuración, Entonces se usa el indicado, el argumento prevalece y los valores fuera de 1 a 65535 se rechazan

## Precondiciones

- Se controlan el argumento y la variable de entorno.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| puertos válidos | `1`, `65535`, `9001` | Límites y valor intermedio |
| puertos inválidos | `0`, `65536`, `-1`, `abc`, vacío | Rechazados con mensaje en español |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Resolver con solo la variable `SRI_DESCARGAS_PORT=9001` | El puerto es `9001` |
| 2 | Sistema | Resolver con variable `9001` y argumento `--port 9002` | El puerto es `9002` |
| 3 | Sistema | Resolver con cada puerto inválido | Falla con un mensaje en español que nombra el origen del valor |

## Resultado esperado final

El puerto es configurable, el argumento gana y los valores inválidos se rechazan.

## Observaciones

N/A
