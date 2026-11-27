---
id: TC-008
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-27
perspective: Error
priority: High
criterion: AC-004
parent: US-015
created_by: "Patricio"
---
# TC-008 — Dado un listado con dos receptores distintos, Cuando se envía, Entonces responde 422 INVALID_LISTING_FILE indicando la cantidad de receptores sin repetirlos

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | Dos filas con receptores 1710034065 y 0102030400 [propuesto] | Dos clientes |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía el listado. | Responde 422. |
| 2 | Sistema | Cuenta los receptores distintos. | El mensaje dice que trae 2 receptores distintos y que un trabajo procesa un solo cliente. |

## Resultado esperado final

Respuesta 422 `INVALID_LISTING_FILE`; ninguna identificación aparece en el mensaje.

## Observaciones

Una fila con clave y receptor vacío, o un receptor inválido, también responde 422 `INVALID_LISTING_FILE`.
