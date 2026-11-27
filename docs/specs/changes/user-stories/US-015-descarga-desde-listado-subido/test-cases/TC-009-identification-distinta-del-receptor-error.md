---
id: TC-009
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-27
perspective: Error
priority: High
criterion: AC-004
parent: US-015
created_by: "Patricio"
---
# TC-009 — Dado un listado de un receptor, Cuando se envía una identification válida pero distinta, Entonces responde 422 LISTING_IDENTIFICATION_MISMATCH con el receptor enmascarado

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | Listado con receptor 1710034065 [propuesto] |  |
| identification | 0102030400 | Cédula válida distinta |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía el archivo y la identification distinta. | Responde 422. |
| 2 | Sistema | Compara con el receptor. | `error.code` = `LISTING_IDENTIFICATION_MISMATCH` y el mensaje muestra el receptor parcialmente oculto. |

## Resultado esperado final

Respuesta 422 sin crear trabajo; el RUC o cédula completo no aparece en la respuesta.

## Observaciones

Una identification con formato inválido responde 422 `INVALID_PARAMETERS`, antes de leer el archivo.
