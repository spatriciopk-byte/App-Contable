---
id: TC-007
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: High
criterion: AC-003
parent: WI-002
created_by: "Patricio"
---
# TC-007 — Dado puertos en los bordes del rango, Cuando se carga la configuración, Entonces 1 y 65535 son válidos y 0 y 65536 no

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.
- Se ejecuta desde una carpeta temporal sin otros archivos `.env`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| válidos | `1`, `65535` | Bordes del rango |
| inválidos | `0`, `65536` | Fuera del rango |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar con `SRI_DESCARGAS_PORT=1` y con `65535` | Se aceptan |
| 2 | Sistema | Cargar con `SRI_DESCARGAS_PORT=0` y con `65536` | Fallan con un mensaje en español que nombra `SRI_DESCARGAS_PORT` |

## Resultado esperado final

El rango válido del puerto es de 1 a 65535.

## Observaciones

N/A
