---
id: TC-043
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: High
criterion: AC-011
parent: US-002
created_by: "Patricio"
---
# TC-043 — Dado un trabajo que llega a `COMPLETED` o `FAILED`, Cuando termina, Entonces el trabajo ya no conserva la clave ni el mensaje de error la repite

## Precondiciones

- Sin servidor; ejecutor simulado que falla con un mensaje.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| sri_password | `Cl4ve-F1ctic1a` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Llevar el trabajo a `COMPLETED` y a `FAILED` | Estado final alcanzado |
| 2 | Sistema | Inspeccionar el trabajo y su `error` | La clave ya no existe en el objeto ni en el mensaje |

## Resultado esperado final

La clave solo vive mientras el trabajo está en curso.

## Observaciones

—
