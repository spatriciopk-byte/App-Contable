---
id: TC-020
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-27
perspective: Happy Path
priority: Medium
criterion: AC-009
parent: US-015
created_by: "Patricio"
---
# TC-020 — Dado el endpoint nuevo, Cuando se revisan el manual, el contrato y el OpenAPI, Entonces el endpoint y sus códigos de error están documentados con ejemplos

## Precondiciones

- Repositorio con el manual en docs/manual-api, el contrato en docs/architecture/api-descargas y la aplicación importable.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Documentos | manual-api/README.md, API-003 y /openapi.json |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Revisor | Ejecuta las pruebas guardianas del estándar de API. | El manual lista la operación y todos los códigos de error. |
| 2 | Revisor | Lee la operación en el OpenAPI. | Tiene resumen, descripción, formulario multipart con ejemplo y los códigos 202, 401, 403, 409, 413, 422 y 500. |

## Resultado esperado final

Las pruebas api/CR-004, CR-005 y CR-006 pasan y el contrato API-003 describe el endpoint.

## Observaciones

El contrato API-003 no tiene prueba automática; se revisa a mano.
