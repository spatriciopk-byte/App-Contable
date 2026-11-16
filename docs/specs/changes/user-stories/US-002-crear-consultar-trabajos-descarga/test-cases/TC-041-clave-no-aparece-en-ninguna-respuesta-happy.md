---
id: TC-041
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-011
parent: US-002
created_by: "Patricio"
---
# TC-041 — Dado un trabajo creado con una clave, Cuando se consulta por POST, GET y 409, Entonces la clave no aparece en ninguna respuesta

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `Cl4ve-F1ctic1a` [propuesto] |  |
| date_from | `2026-03-01` [propuesto] |  |
| date_to | `2026-03-31` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Aplicación consumidora | Consultar el trabajo con `GET` | No contiene la clave |
| 3 | Aplicación consumidora | Enviar un segundo POST | El `409` tampoco contiene la clave |

## Resultado esperado final

Ninguna respuesta contiene la clave.

## Observaciones

La clave se busca como texto literal en todo el cuerpo.
