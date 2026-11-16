---
id: TC-008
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
# TC-008 — Dado un rango que abarca 13 meses calendario, Cuando se envía la solicitud, Entonces responde `422` `INVALID_PARAMETERS`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Hoy = `2026-11-16` [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2025-11-15` [propuesto] |  |
| date_to | `2026-11-14` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Sistema | Contar meses calendario inclusive | De noviembre 2025 a noviembre 2026 son 13 meses: rechaza |

## Resultado esperado final

Responde `422` `INVALID_PARAMETERS`.

## Observaciones

Los meses se cuentan como calendario inclusive (MD-001, regla 5).
