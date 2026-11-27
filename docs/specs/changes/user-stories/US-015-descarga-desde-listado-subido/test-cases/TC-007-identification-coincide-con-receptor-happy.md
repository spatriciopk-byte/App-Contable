---
id: TC-007
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-27
perspective: Happy Path
priority: High
criterion: AC-004
parent: US-015
created_by: "Patricio"
---
# TC-007 — Dado un listado con un solo receptor, Cuando se envía identification igual al receptor (con espacios alrededor), Entonces responde 202

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | Listado con receptor 1710034065 [propuesto] | Un solo receptor |
| identification | "  1710034065 " | Con espacios; se recortan |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía el archivo y `identification`. | El servidor compara con el receptor del archivo. |
| 2 | Sistema | Crea el trabajo. | Responde 202. |

## Resultado esperado final

Respuesta 202; el trabajo procesa al cliente tomado de `IDENTIFICACION_RECEPTOR`.

## Observaciones

Sin `identification` el resultado es el mismo.
