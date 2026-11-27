---
id: TC-002
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-27
perspective: Error
priority: High
criterion: AC-001
parent: US-015
created_by: "Patricio"
---
# TC-002 — Dado un listado válido, Cuando se envía la petición sin cabecera Authorization, Entonces responde 401 TOKEN_MISSING y no crea ningún trabajo

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | listado-ficticio.txt [propuesto] | Válido |
| Authorization | (ausente) | Sin token |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía el POST sin la cabecera Authorization. | El servidor rechaza la petición. |
| 2 | Sistema | Comprueba el token antes de crear el trabajo. | Responde 401 con el código `TOKEN_MISSING`. |

## Resultado esperado final

Respuesta 401 con el formato único de error y `error.code` = `TOKEN_MISSING`; no existe ningún trabajo nuevo.

## Observaciones

Con un cuerpo mayor al límite la respuesta es 413 (ver TC de límite de tamaño).
