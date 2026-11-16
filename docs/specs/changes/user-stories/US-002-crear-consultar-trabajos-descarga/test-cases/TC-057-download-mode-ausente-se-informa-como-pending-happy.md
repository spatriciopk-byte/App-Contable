---
id: TC-057
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-016
parent: US-002
created_by: "Patricio"
---
# TC-057 — Dado un cuerpo sin `download_mode`, Cuando se crea el trabajo, Entonces el trabajo informa `PENDING`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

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
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba sin `download_mode` | Se completa el paso |
| 2 | Aplicación consumidora | Consultar el trabajo | `download_mode` es `PENDING` |

## Resultado esperado final

El modo por defecto es `PENDING`.

## Observaciones

—
