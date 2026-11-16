---
id: TC-030
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-007
parent: WI-003
created_by: "Patricio"
---
# TC-030 — Dado la lista blanca de cada ambiente, Cuando se leen los orígenes CORS, Entonces dev tiene el origen local y qa y prod ninguno

## Precondiciones

- Repositorio clonado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| dev | `http://127.0.0.1:3000` | |
| qa y prod | vacío | Se agrega el dominio de cada ambiente al desplegar |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Leer `config/allowlist.dev.toml` | `allowed_origins = [http://127.0.0.1:3000]` |
| 2 | Sistema | Leer `config/allowlist.qa.toml` y `config/allowlist.prod.toml` | `allowed_origins = []` |

## Resultado esperado final

Cada ambiente expone solo los orígenes que le corresponden.

## Observaciones

N/A
