---
id: TC-052
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-014
parent: US-002
created_by: "Patricio"
---
# TC-052 — Dado un `date_to` en un mes posterior al actual, Cuando se envía la solicitud, Entonces responde `422` y no se recorta

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Hoy = `2026-11-16` [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2026-10-01` [propuesto] |  |
| date_to | `2026-12-31` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |

## Resultado esperado final

Responde `422` `INVALID_PARAMETERS`; no se crea trabajo.

## Observaciones

—
