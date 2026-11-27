---
id: TC-018
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-27
perspective: Error
priority: Medium
criterion: AC-008
parent: US-015
created_by: "Patricio"
---
# TC-018 — Dado un Content-Length muy superior al límite, Cuando se envía con o sin token, Entonces responde 413 sin leer el cuerpo

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.
- Límite de tamaño pequeño [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Body | 200000 bytes de relleno en la parte `file` | Mucho mayor que el límite |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía el cuerpo con token. | Responde 413 `LISTING_TOO_LARGE`. |
| 2 | Aplicación consumidora | Envía el mismo cuerpo sin token. | También responde 413: la comprobación por `Content-Length` no depende del token. |

## Resultado esperado final

Ambas respuestas son 413 y no se crea ningún trabajo.

## Observaciones

Cambio de WI-009: el 413 por tamaño se responde antes que el 401.
