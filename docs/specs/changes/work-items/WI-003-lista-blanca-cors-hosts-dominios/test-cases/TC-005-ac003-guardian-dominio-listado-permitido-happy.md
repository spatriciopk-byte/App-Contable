---
id: TC-005
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-003
parent: WI-003
created_by: "Patricio"
---
# TC-005 — Dado un dominio de `allowed_domains`, Cuando se valida su URL, Entonces el guardián la permite

## Precondiciones

- El guardián de URLs salientes está creado con la lista `allowed_domains` indicada (entorno de desarrollo, equipo local).
- Las respuestas HTTP se simulan; no hay acceso a internet.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `allowed_domains` | `["cel.sri.gob.ec", "srienlinea.sri.gob.ec"]` | Valores por defecto |
| URL permitida | `https://cel.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline` | Dominio listado |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar la URL de `cel.sri.gob.ec` | Se permite |
| 2 | Sistema | Validar `https://srienlinea.sri.gob.ec/` | Se permite |

## Resultado esperado final

Las URLs de los dominios listados pasan el guardián.

## Observaciones

N/A
