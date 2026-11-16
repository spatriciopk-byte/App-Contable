---
id: TC-008
type: test-case
status: Ready
test_type: [Unit, Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-003
parent: WI-002
created_by: "Patricio"
---
# TC-008 — Dado un host vacío o solo con espacios definido en el `.env`, Cuando se arranca el motor, Entonces termina con código 1 y un mensaje que nombra `SRI_DESCARGAS_HOST`

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.
- Se ejecuta desde una carpeta temporal sin otros archivos `.env`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_HOST` (`.env`) | vacío y `   ` | Host inválido |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Operador | Crear un `.env` con `SRI_DESCARGAS_HOST=` y luego con espacios | El archivo existe |
| 2 | Sistema | Arrancar el motor en cada caso | Termina con código 1 y un mensaje en español que nombra `SRI_DESCARGAS_HOST`; no inicia el servidor |

## Resultado esperado final

Un host vacío proveniente del `.env` impide el arranque.

## Observaciones

TC-030 de US-001 cubre el host vacío en el entorno; este caso cubre el `.env` y los espacios.
