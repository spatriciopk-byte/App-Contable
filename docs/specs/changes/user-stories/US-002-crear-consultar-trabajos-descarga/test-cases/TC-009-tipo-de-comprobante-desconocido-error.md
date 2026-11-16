---
id: TC-009
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Error
priority: Medium
criterion: AC-002
parent: US-002
created_by: "Patricio"
---
# TC-009 — Dado un código de tipo de comprobante desconocido, Cuando se envía la solicitud, Entonces responde `422` `INVALID_PARAMETERS`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2026-03-01` [propuesto] |  |
| date_to | `2026-03-31` [propuesto] |  |
| voucher_types | `["01","99"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Sistema | Validar `voucher_types` | Rechaza el código `99` |

## Resultado esperado final

Responde `422`; no se crea trabajo.

## Observaciones

También se rechazan `1`, `001` y `AB`.
