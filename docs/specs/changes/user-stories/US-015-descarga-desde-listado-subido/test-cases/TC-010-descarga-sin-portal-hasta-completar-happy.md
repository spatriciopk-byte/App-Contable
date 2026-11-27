---
id: TC-010
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-27
perspective: Happy Path
priority: High
criterion: AC-005
parent: US-015
created_by: "Patricio"
---
# TC-010 — Dado un listado válido y el web service simulado, Cuando el trabajo se ejecuta, Entonces descarga y concilia las claves sin abrir el portal ni pedir la clave del SRI

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.
- Web service del SRI simulado con respuestas AUTORIZADO para las claves del listado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | Listado con 2 claves [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía el listado. | Responde 202. |
| 2 | Aplicación consumidora | Consulta el trabajo hasta que termine. | El paso nunca es LOGGING_IN ni FETCHING_LISTINGS y nunca hay AWAITING_CAPTCHA. |
| 3 | Sistema | Termina el trabajo. | `status` COMPLETED y resumen de conciliación con 2 descargadas. |

## Resultado esperado final

Trabajo COMPLETED con el resumen de conciliación; la sesión del portal no se abrió.

## Observaciones

Los errores de ejecución posibles son SRI_UNAVAILABLE, STORAGE_ERROR e INTERNAL_ERROR.
