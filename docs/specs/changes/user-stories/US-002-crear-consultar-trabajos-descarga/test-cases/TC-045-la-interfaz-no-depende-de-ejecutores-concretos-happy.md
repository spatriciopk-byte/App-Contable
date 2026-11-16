---
id: TC-045
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-012
parent: US-002
created_by: "Patricio"
---
# TC-045 — Dado el código de interfaces y casos de uso, Cuando se revisan sus importaciones, Entonces no importan ninguna implementación concreta del ejecutor

## Precondiciones

- Código fuente de `sri_descargas`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Capas | `interfaces` y `application` |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Revisar las importaciones con `lint-imports` y una prueba estática | Solo dependen del puerto |

## Resultado esperado final

La dependencia apunta al puerto.

## Observaciones

La composición con la implementación concreta ocurre solo en el arranque.
