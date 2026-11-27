---
id: TC-001
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-27
perspective: Happy Path
priority: High
criterion: AC-001
parent: US-015
created_by: "Patricio"
---
# TC-001 — Dado un listado del SRI válido y un token Bearer, Cuando se envía POST /v1/downloads/from-listing por multipart, Entonces responde 202 con el job_id y la cabecera Location

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.
- No hay ningún trabajo activo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | listado-ficticio.txt con 2 filas (claves 0510202601999999999900110010010000001011234567810 y 1810202601999999999900110010010000001021234567813) [propuesto] | Formato exacto del SRI |
| download_mode | PENDING | Opcional |
| Authorization | Bearer prueba | Token no vacío |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía POST /v1/downloads/from-listing con la parte `file` y `download_mode=PENDING`. | El servidor acepta la petición. |
| 2 | Sistema | Valida el listado y crea el trabajo. | Responde 202 con `job_id`, `status` QUEUED, `effective_date_from` y `effective_date_to`. |

## Resultado esperado final

Respuesta 202 con cabecera `Location: /v1/downloads/{job_id}` y el cuerpo con los cuatro campos; el trabajo existe y es consultable.

## Observaciones

Cubre la forma multipart y la autenticación Bearer del endpoint.
