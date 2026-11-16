---
id: TC-015
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-007
parent: US-001
created_by: "Patricio"
---
# TC-015 — Dado un fallo inesperado en una ruta, Cuando se produce una excepción no controlada, Entonces responde `500` con `INTERNAL_ERROR` sin trazas ni detalles internos

## Precondiciones

- Existe una ruta de prueba que lanza una excepción (`RuntimeError` con un texto interno).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| mensaje interno de la excepción | `detalle interno secreto` [propuesto] | No debe aparecer en la respuesta |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Invocar la ruta que falla | Responde `500` |
| 2 | Aplicación consumidora | Leer el cuerpo completo | Trae `error.code` igual a `INTERNAL_ERROR`; no contiene `Traceback`, el nombre de la excepción ni el texto interno |

## Resultado esperado final

Respuesta `500` con formato único y sin ningún dato interno.

## Observaciones

N/A
