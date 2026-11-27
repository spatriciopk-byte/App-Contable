---
id: TC-005
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-27
perspective: Error
priority: High
criterion: AC-003
parent: US-015
created_by: "Patricio"
---
# TC-005 — Dado un archivo sin el encabezado de 12 columnas del SRI, Cuando se envía, Entonces responde 422 INVALID_LISTING_FILE nombrando las columnas faltantes

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | Texto con tabulaciones sin la columna IDENTIFICACION_RECEPTOR [propuesto] | Encabezado incompleto |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía el archivo. | Responde 422. |
| 2 | Sistema | Valida el encabezado. | `error.code` = `INVALID_LISTING_FILE` y el mensaje nombra las columnas que faltan. |

## Resultado esperado final

Respuesta 422 sin crear ningún trabajo; el mensaje no repite el contenido del archivo.

## Observaciones

Un archivo cualquiera de texto produce el mismo error.
