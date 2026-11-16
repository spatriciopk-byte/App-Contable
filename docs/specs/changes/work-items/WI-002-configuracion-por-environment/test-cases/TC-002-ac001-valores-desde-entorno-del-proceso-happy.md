---
id: TC-002
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-001
parent: WI-002
created_by: "Patricio"
---
# TC-002 — Dado host y puerto definidos en el entorno del proceso, Cuando se carga la configuración, Entonces se usan esos valores

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.
- Se ejecuta desde una carpeta temporal sin otros archivos `.env`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_HOST` | `127.0.0.1` | Entorno del proceso |
| `SRI_DESCARGAS_PORT` | `9001` [propuesto] | Entorno del proceso |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Operador | Definir las dos variables en el entorno del proceso, sin `.env` | Las variables están definidas |
| 2 | Sistema | Cargar la configuración | `host = 127.0.0.1` y `port = 9001` |

## Resultado esperado final

La configuración toma host y puerto del entorno del proceso.

## Observaciones

Datos propuestos; el criterio no fija valores concretos.
