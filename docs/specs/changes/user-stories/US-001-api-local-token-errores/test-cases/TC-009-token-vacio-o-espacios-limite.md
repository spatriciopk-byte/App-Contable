---
id: TC-009
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-004
parent: US-001
created_by: "Patricio"
---
# TC-009 — Dado el validador inicial, Cuando el token está vacío o solo tiene espacios, Entonces el resultado es inválido

## Precondiciones

- Está registrado `AnyTokenValidator`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| token | `` (vacío), ` `, `   `, tabulación y salto de línea | Límite entre vacío y no vacío |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Invocar `validate` con cada valor | Devuelve `INVALID` en todos los casos |

## Resultado esperado final

Un token compuesto solo por espacios en blanco no se acepta.

## Observaciones

En el borde HTTP, un token vacío se detecta antes de llegar al validador y responde `TOKEN_MISSING` (ver TC-007).
