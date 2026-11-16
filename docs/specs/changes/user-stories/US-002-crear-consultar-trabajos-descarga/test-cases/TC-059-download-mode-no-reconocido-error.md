---
id: TC-059
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-016
parent: US-002
created_by: "Patricio"
---
# TC-059 — Dado un `download_mode` no reconocido, Cuando se envía la solicitud, Entonces responde `422` `INVALID_PARAMETERS`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| download_mode | `NONE`, `RETRY` y cadena vacía [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba con cada valor | Se completa el paso |

## Resultado esperado final

Responde `422`; no se crea trabajo.

## Observaciones

—
