---
id: TC-008
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-003
parent: WI-003
created_by: "Patricio"
---
# TC-008 — Dado un dominio permitido que redirige a otro no listado, Cuando el cliente sigue la redirección, Entonces se bloquea el segundo salto

## Precondiciones

- El guardián de URLs salientes está creado con la lista `allowed_domains` indicada (entorno de desarrollo, equipo local).
- Las respuestas HTTP se simulan; no hay acceso a internet.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `allowed_domains` | `["cel.sri.gob.ec"]` [propuesto] | |
| redirección | `302` de `https://cel.sri.gob.ec/a` a `https://otro.example.com/b` [propuesto] | Respuesta simulada |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Pedir `https://cel.sri.gob.ec/a` con el cliente guardado y redirecciones activas | La primera petición se realiza |
| 2 | Sistema | Seguir la redirección a `otro.example.com` | Se bloquea con el error de bloqueo |
| 3 | Sistema | Revisar las llamadas registradas | Solo existe la petición a `cel.sri.gob.ec` |

## Resultado esperado final

Una redirección no sirve para saltarse la lista de dominios.

## Observaciones

Datos propuestos; el criterio no fija valores concretos.
