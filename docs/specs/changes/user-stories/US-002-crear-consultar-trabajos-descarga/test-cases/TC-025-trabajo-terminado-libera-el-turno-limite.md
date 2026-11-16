---
id: TC-025
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Boundary
priority: High
criterion: AC-005
parent: US-002
created_by: "Patricio"
---
# TC-025 — Dado un trabajo que llegó a un estado final, Cuando se envía otro POST, Entonces se acepta con `202`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- El trabajo anterior está en `COMPLETED` (se repite con `FAILED`).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2026-03-01` [propuesto] |  |
| date_to | `2026-03-31` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Aplicación consumidora | Consultar ambos trabajos | El anterior sigue consultable y el nuevo está `QUEUED` |

## Resultado esperado final

Responde `202`; solo hay un trabajo activo.

## Observaciones

—
