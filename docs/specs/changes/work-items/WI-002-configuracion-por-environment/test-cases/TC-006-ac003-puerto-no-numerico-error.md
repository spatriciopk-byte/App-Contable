---
id: TC-006
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-003
parent: WI-002
created_by: "Patricio"
---
# TC-006 — Dado un puerto no numérico, Cuando se carga la configuración, Entonces falla con un mensaje en español que nombra `SRI_DESCARGAS_PORT`

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.
- Se ejecuta desde una carpeta temporal sin otros archivos `.env`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_PORT` | `abc` [propuesto] | No numérico |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar la configuración con `SRI_DESCARGAS_PORT=abc` | Falla con un error de configuración en español que nombra `SRI_DESCARGAS_PORT` |
| 2 | Sistema | Arrancar el motor con ese valor | Termina con código de salida 1 y no inicia el servidor |

## Resultado esperado final

Un puerto no numérico impide el arranque con un mensaje claro.

## Observaciones

TC-030 de US-001 cubre el arranque con puerto fuera de rango; este caso cubre el valor no numérico.
