---
id: TC-006
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-27
perspective: Boundary
priority: Medium
criterion: AC-003
parent: US-015
created_by: "Patricio"
---
# TC-006 — Dado un archivo vacío o con solo claves inválidas, Cuando se envía, Entonces responde 422 INVALID_LISTING_FILE y no ocupa el turno de ningún trabajo

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.
- No hay trabajo activo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | (a) archivo de 0 bytes; (b) encabezado válido con solo la clave `12345` [propuesto] | Dos variantes |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía el archivo vacío. | Responde 422 `INVALID_LISTING_FILE`. |
| 2 | Aplicación consumidora | Envía el archivo con solo claves inválidas. | Responde 422 `INVALID_LISTING_FILE`. |
| 3 | Aplicación consumidora | Envía después un listado válido. | Responde 202: el turno no quedó ocupado. |

## Resultado esperado final

Ambos casos responden 422 y no crean trabajo; un listado válido posterior se acepta.

## Observaciones

La interpretación de «sin claves» es «sin ninguna clave válida».
