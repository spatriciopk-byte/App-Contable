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
# TC-016 — Dado el repositorio, Cuando se lee `config/allowlist.<ambiente>.toml`, Entonces está versionado con los valores por defecto seguros

## Precondiciones

- Repositorio clonado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| valores dev | CORS solo `http://127.0.0.1:3000`; hosts `127.0.0.1` y `localhost`; dominios `cel.sri.gob.ec` y `srienlinea.sri.gob.ec` | `config/allowlist.dev.toml` |
| valores qa y prod | CORS vacío; mismos hosts y dominios | `config/allowlist.qa.toml` y `config/allowlist.prod.toml` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Comprobar que `config/allowlist.<ambiente>.toml` no está ignorado por git | Está versionable |
| 2 | Sistema | Leer cada archivo con el adaptador | En dev, `allowed_origins = [http://127.0.0.1:3000]`; en qa y prod, `[]`; en los tres, `allowed_hosts = [127.0.0.1, localhost]` y `allowed_domains = [cel.sri.gob.ec, srienlinea.sri.gob.ec]` |

## Resultado esperado final

El archivo versionado trae una política segura por defecto.

## Observaciones

N/A
