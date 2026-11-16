---
id: TC-002
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-001
parent: US-002
created_by: "Patricio"
---
# TC-002 — Dado un período de un solo día (`date_from` igual a `date_to`), Cuando se envía `POST /v1/downloads`, Entonces responde `202` y el trabajo queda `QUEUED`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Hoy = `2026-11-16` [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2026-03-10` [propuesto] |  |
| date_to | `2026-03-10` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Sistema | Resolver el rango efectivo | `effective_date_from` y `effective_date_to` valen `2026-03-10` |

## Resultado esperado final

Responde `202`; el rango efectivo es de un solo día.

## Observaciones

Con fechas iguales se cumple `date_from` ≤ `date_to`; no es un error.
