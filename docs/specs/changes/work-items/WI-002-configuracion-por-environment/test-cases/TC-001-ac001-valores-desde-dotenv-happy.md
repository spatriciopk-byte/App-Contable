---
id: TC-001
type: test-case
status: Ready
test_type: [Unit, Integration]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-001
parent: WI-002
created_by: "Patricio"
---
# TC-001 — Dado un `.env` en la carpeta de ejecución con host y puerto, Cuando se carga la configuración, Entonces se usan esos valores

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.
- Se ejecuta desde una carpeta temporal sin otros archivos `.env`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_HOST` | `localhost` [propuesto] | Definido solo en `.env` |
| `SRI_DESCARGAS_PORT` | `8800` [propuesto] | Definido solo en `.env` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Operador | Crear `.env` con las dos variables y ninguna en el entorno del proceso | El archivo existe en la carpeta de ejecución |
| 2 | Sistema | Cargar la configuración | `host = localhost` y `port = 8800` |

## Resultado esperado final

La configuración toma host y puerto del `.env` de la carpeta de ejecución.

## Observaciones

No repite TC-029 de US-001 (arranque con variables de entorno).
