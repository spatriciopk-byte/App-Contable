---
id: TC-018
type: test-case
status: Ready
test_type: [Unit, Integration]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-010
parent: US-001
created_by: "Patricio"
---
# TC-018 — Dado un arranque sin argumentos ni variable de entorno, Cuando se resuelve la configuración, Entonces el puerto es `8765`

## Precondiciones

- `SRI_DESCARGAS_PORT` no está definida.
- No se pasa `--port`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| puerto | `8765` | Valor por defecto |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Resolver la configuración de arranque | El puerto es `8765` |
| 2 | Sistema | Arrancar el servidor | Escucha en `127.0.0.1:8765` |

## Resultado esperado final

El servidor escucha por defecto en el puerto `8765`.

## Observaciones

N/A
