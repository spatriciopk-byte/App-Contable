---
id: TC-003
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-002
parent: WI-002
created_by: "Patricio"
---
# TC-003 — Dado `--port`, variable de entorno y `.env` con puertos distintos, Cuando se carga la configuración, Entonces prevalece `--port`

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.
- Se ejecuta desde una carpeta temporal sin otros archivos `.env`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `--port` | `7001` [propuesto] | Argumento |
| `SRI_DESCARGAS_PORT` (entorno) | `7002` [propuesto] | |
| `SRI_DESCARGAS_PORT` (`.env`) | `7003` [propuesto] | |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Operador | Definir las tres fuentes con valores distintos | Las tres fuentes existen |
| 2 | Sistema | Cargar la configuración con `--port 7001` | `port = 7001` |

## Resultado esperado final

El argumento `--port` prevalece sobre el entorno y el `.env`.

## Observaciones

Datos propuestos; el criterio no fija valores concretos.
