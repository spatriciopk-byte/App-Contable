---
id: TC-016
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-007
parent: WI-003
created_by: "Patricio"
---
# TC-016 — Dado el repositorio, Cuando se lee `config/allowlist.toml`, Entonces está versionado con los valores por defecto seguros

## Precondiciones

- Repositorio clonado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| valores | CORS vacío; hosts `127.0.0.1` y `localhost`; dominios `cel.sri.gob.ec` y `srienlinea.sri.gob.ec` | Por defecto |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Comprobar que `config/allowlist.toml` no está ignorado por git | Está versionable |
| 2 | Sistema | Leer el archivo con el adaptador | `allowed_origins = []`, `allowed_hosts = [127.0.0.1, localhost]`, `allowed_domains = [cel.sri.gob.ec, srienlinea.sri.gob.ec]` |

## Resultado esperado final

El archivo versionado trae una política segura por defecto.

## Observaciones

N/A
