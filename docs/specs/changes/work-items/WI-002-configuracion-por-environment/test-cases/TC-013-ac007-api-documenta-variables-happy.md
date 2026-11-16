---
id: TC-013
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-007
parent: WI-002
created_by: "Patricio"
---
# TC-013 — Dado el manual, el contrato técnico y el OpenAPI, Cuando se revisan, Entonces describen las variables de entorno

## Precondiciones

- Aplicación creada con `create_app()`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| variables | `SRI_DESCARGAS_HOST`, `SRI_DESCARGAS_PORT` | |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Buscar las variables en `docs/manual-api/README.md` | Figuran con su valor por defecto y la precedencia |
| 2 | Sistema | Buscar las variables en `docs/architecture/api-descargas/` | Figuran en el contrato técnico |
| 3 | Sistema | Crear la aplicación con `host=localhost` y `port=9100` y leer su descripción OpenAPI | La descripción muestra `localhost:9100` y no el valor por defecto |

## Resultado esperado final

La documentación de la API refleja la configuración por entorno.

## Observaciones

Cumple el estándar de API (`api/CR-004` a `CR-006`).
