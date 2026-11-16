---
id: TC-024
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-012
parent: US-001
created_by: "Patricio"
---
# TC-024 — Dado el catálogo completo de errores, Cuando se revisa el manual de uso, Entonces cada código de `ErrorCode` figura en el manual

## Precondiciones

- El manual existe en `docs/manual-api/README.md`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| catálogo | Los 19 valores de `ErrorCode` | Incluye los de ejecución del trabajo |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Recorrer los valores de `ErrorCode` y buscar cada uno entre acentos graves en el manual | Ninguno falta |

## Resultado esperado final

El manual documenta todos los códigos del catálogo.

## Observaciones

Se verifica con la prueba de `api/CR-005`.
