---
id: TC-017
type: test-case
status: Obsolete
test_type: [Unit, Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-009
parent: WI-002
created_by: "Patricio"
---
# TC-017 — Dado un host no local, Cuando se arranca el motor, Entonces termina con código 1 y un mensaje que nombra `SRI_DESCARGAS_HOST`

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.
- Se ejecuta desde una carpeta temporal sin otros archivos `.env`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| hosts inválidos | `0.0.0.0`, `192.168.1.20` [propuesto] | No locales |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar con `SRI_DESCARGAS_HOST=0.0.0.0` | Termina con código 1 y un mensaje en español que nombra `SRI_DESCARGAS_HOST`; no inicia el servidor |
| 2 | Sistema | Repetir con `192.168.1.20` | Mismo resultado |

## Resultado esperado final

Un host no local nunca expone la API a la red.

## Observaciones

Obsoleto desde WI-003 (AC-011): un host no local ya no se rechaza por ser no local sino por no figurar en `allowed_hosts`. Lo reemplaza WI-003/TC-022.
