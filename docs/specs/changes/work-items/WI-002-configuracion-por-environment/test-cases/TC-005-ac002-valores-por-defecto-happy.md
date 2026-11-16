---
id: TC-005
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-002
parent: WI-002
created_by: "Patricio"
---
# TC-005 — Dado que no hay `--port`, variables ni `.env`, Cuando se carga la configuración, Entonces se usan `127.0.0.1` y `8765`

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.
- Se ejecuta desde una carpeta temporal sin otros archivos `.env`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| host por defecto | `127.0.0.1` | |
| puerto por defecto | `8765` | |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar la configuración sin ninguna fuente | `host = 127.0.0.1` y `port = 8765` |

## Resultado esperado final

Sin ninguna fuente rigen los valores por defecto.

## Observaciones

N/A
