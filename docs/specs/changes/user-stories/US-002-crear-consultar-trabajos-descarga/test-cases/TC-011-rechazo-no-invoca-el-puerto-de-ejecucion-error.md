---
id: TC-011
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-002
parent: US-002
created_by: "Patricio"
---
# TC-011 — Dado una solicitud inválida, Cuando se envía, Entonces no se invoca el puerto de ejecución (no se abre el navegador)

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- El ejecutor simulado cuenta sus invocaciones.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2026-11-17` [propuesto] |  |
| date_to | `2026-11-30` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Sistema | Consultar el contador del ejecutor | Cero invocaciones |

## Resultado esperado final

Responde `422` y el ejecutor no fue invocado.

## Observaciones

El navegador solo lo abre un ejecutor real; que el puerto no se invoque lo garantiza.
