---
id: TC-018
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-008
parent: WI-003
created_by: "Patricio"
---
# TC-018 — Dado el manual, el contrato técnico y el OpenAPI, Cuando se revisan, Entonces documentan las tres listas y el error `HOST_NOT_ALLOWED`

## Precondiciones

- Aplicación creada con `create_app()`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| términos | `allowlist.toml`, `allowed_origins`, `allowed_hosts`, `allowed_domains`, `HOST_NOT_ALLOWED` | |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Buscar los términos en `docs/manual-api/README.md` | Todos figuran, con el comportamiento de CORS |
| 2 | Sistema | Buscar los términos en `docs/architecture/api-descargas/` | Figuran en el contrato técnico |
| 3 | Sistema | Comprobar que `HOST_NOT_ALLOWED` figura en el enum de errores y en el manual | Cumple `api/CR-005` |

## Resultado esperado final

La documentación de la API refleja las listas y el nuevo error.

## Observaciones

Cumple el estándar de API (`api/CR-004` a `CR-006`).
