---
id: TC-007
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: High
criterion: AC-003
parent: WI-003
created_by: "Patricio"
---
# TC-007 — Dado `allowed_domains` con un dominio, Cuando se validan un subdominio y un dominio con sufijo parecido, Entonces el subdominio solo pasa si se lista y el parecido se bloquea

## Precondiciones

- El guardián de URLs salientes está creado con la lista `allowed_domains` indicada (entorno de desarrollo, equipo local).
- Las respuestas HTTP se simulan; no hay acceso a internet.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `allowed_domains` | `["sri.gob.ec"]` [propuesto] | |
| sufijo falso | `evilsri.gob.ec` | Termina igual pero no es subdominio |
| subdominio | `cel.sri.gob.ec` | No listado explícitamente |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar `https://evilsri.gob.ec/` | Se bloquea |
| 2 | Sistema | Validar `https://cel.sri.gob.ec/` con la lista `["sri.gob.ec"]` | Se bloquea (el subdominio no coincide si no se lista) |
| 3 | Sistema | Validar `https://cel.sri.gob.ec/` con la lista `["cel.sri.gob.ec"]` | Se permite |
| 4 | Sistema | Validar `https://cel.sri.gob.ec.evil.example.com/` | Se bloquea |

## Resultado esperado final

La coincidencia es exacta por nombre de dominio (BR-03); un sufijo parecido nunca coincide.

## Observaciones

Si la regla de subdominios cambia (p. ej. `*.sri.gob.ec`), este caso debe revisarse.
