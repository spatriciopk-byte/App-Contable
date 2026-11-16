---
id: TC-006
type: test-case
status: Ready
test_type: [Unit, Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-003
parent: WI-003
created_by: "Patricio"
---
# TC-006 — Dado un dominio fuera de `allowed_domains`, Cuando el cliente intenta conectarse, Entonces se bloquea y no se realiza ninguna conexión

## Precondiciones

- El guardián de URLs salientes está creado con la lista `allowed_domains` indicada (entorno de desarrollo, equipo local).
- Las respuestas HTTP se simulan; no hay acceso a internet.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `allowed_domains` | `["cel.sri.gob.ec"]` [propuesto] | |
| URL no permitida | `https://otro.example.com/datos` [propuesto] | No figura |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar la URL no permitida con el guardián | Lanza un error de bloqueo en español |
| 2 | Sistema | Pedir esa URL con el cliente `httpx` guardado (respuestas simuladas con `respx`) | Lanza el error de bloqueo |
| 3 | Sistema | Revisar las llamadas registradas por `respx` | 0 peticiones realizadas |

## Resultado esperado final

Una URL fuera de la lista nunca produce conexión.

## Observaciones

Datos propuestos; el criterio no fija valores concretos.
