---
id: TC-015
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-27
perspective: Error
priority: Medium
criterion: AC-006
parent: US-015
created_by: "Patricio"
---
# TC-015 — Dado un listado válido, Cuando download_mode no es PENDING, FAILED_ONLY ni ALL, Entonces responde 422 INVALID_PARAMETERS

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | Listado válido [propuesto] |  |
| download_mode | all | Distingue mayúsculas |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía `download_mode=all`. | Responde 422. |
| 2 | Sistema | Valida el modo. | `error.code` = `INVALID_PARAMETERS`; no se crea trabajo. |

## Resultado esperado final

Respuesta 422 `INVALID_PARAMETERS` y ningún trabajo creado.

## Observaciones

Los modos válidos son PENDING (por defecto), FAILED_ONLY y ALL.
