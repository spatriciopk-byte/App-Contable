---
id: TC-004
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: High
criterion: AC-002
parent: WI-002
created_by: "Patricio"
---
# TC-004 — Dado un puerto en el entorno y otro en el `.env`, y sin `--port`, Cuando se carga la configuración, Entonces prevalece el entorno

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.
- Se ejecuta desde una carpeta temporal sin otros archivos `.env`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_PORT` (entorno) | `7002` [propuesto] | |
| `SRI_DESCARGAS_PORT` (`.env`) | `7003` [propuesto] | |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Operador | Definir el puerto en el entorno y en el `.env` | Ambas fuentes existen |
| 2 | Sistema | Cargar la configuración sin `--port` | `port = 7002` |

## Resultado esperado final

La variable del entorno prevalece sobre el `.env`.

## Observaciones

Datos propuestos; el criterio no fija valores concretos.
