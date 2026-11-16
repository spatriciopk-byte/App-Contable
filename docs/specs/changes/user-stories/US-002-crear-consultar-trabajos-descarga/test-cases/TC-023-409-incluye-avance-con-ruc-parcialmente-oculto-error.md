---
id: TC-023
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-005
parent: US-002
created_by: "Patricio"
---
# TC-023 — Dado un trabajo en curso con progreso, Cuando se rechaza un nuevo POST, Entonces `error.details` incluye el avance completo con el RUC parcialmente oculto

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Trabajo `RUNNING` con avance conocido (descargados 87 de 412) [propuesto].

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
| 2 | Aplicación consumidora | Inspeccionar `error.details.active_job` | Trae `job_id`, estado, paso, mes y día, descargados, total, faltantes, porcentaje, tiempo transcurrido, tiempo restante e identificación oculta |

## Resultado esperado final

El detalle contiene todos los campos y la identificación no aparece completa.

## Observaciones

El nombre exacto de cada campo se define en MD-006.
