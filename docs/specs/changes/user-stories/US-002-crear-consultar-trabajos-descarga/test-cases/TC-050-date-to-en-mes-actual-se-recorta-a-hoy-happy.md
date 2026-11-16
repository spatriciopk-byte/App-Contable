---
id: TC-050
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-014
parent: US-002
created_by: "Patricio"
---
# TC-050 — Dado un `date_to` posterior a hoy dentro del mes actual, Cuando se crea el trabajo, Entonces se recorta a hoy y se informa el rango efectivo

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Hoy = `2026-11-16` [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2026-01-01` [propuesto] |  |
| date_to | `2026-11-30` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Aplicación consumidora | Consultar el trabajo | `date_to` es `2026-11-30`, `effective_date_from` es `2026-01-01` y `effective_date_to` es `2026-11-16` |

## Resultado esperado final

El trabajo no incluye fechas posteriores a hoy.

## Observaciones

—
