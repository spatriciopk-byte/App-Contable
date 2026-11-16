---
id: TC-053
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-014
parent: US-002
created_by: "Patricio"
---
# TC-053 — Dado un trabajo creado con `effective_date_to` igual a hoy, Cuando el trabajo sigue corriendo después de medianoche, Entonces el rango efectivo no cambia

## Precondiciones

- Prueba de dominio sin servidor; hoy = `2026-11-16` [propuesto] con un reloj fijo inyectado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Reloj | `2026-11-16 23:59` y luego `2026-11-17 00:01` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Crear el trabajo a las 23:59 | `effective_date_to` es `2026-11-16` |
| 2 | Sistema | Avanzar el reloj y consultar | Sigue siendo `2026-11-16` |

## Resultado esperado final

El rango queda fijado al aceptar la solicitud.

## Observaciones

—
