---
id: TC-014
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Low
criterion: AC-006
parent: US-001
created_by: "Patricio"
---
# TC-014 — Dado un error con información adicional, Cuando se arma la respuesta, Entonces incluye `details` y, si no hay información adicional, lo omite

## Precondiciones

- Existen dos rutas de prueba: una lanza `JOB_IN_PROGRESS` con detalle y otra `JOB_NOT_FOUND` sin detalle.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| details | `{"active_job": {"job_id": "abc", "percentage": 21}}` [propuesto] | Objeto opcional |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Provocar el error con detalle | El cuerpo trae `error.details` con el objeto enviado |
| 2 | Aplicación consumidora | Provocar el error sin detalle | El cuerpo no tiene la clave `details` |

## Resultado esperado final

`details` aparece únicamente cuando el error la define.

## Observaciones

N/A
