---
id: TC-004
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: Medium
criterion: AC-002
parent: US-002
created_by: "Patricio"
---
# TC-004 — Dado un RUC de 13 dígitos que no termina en `001`, Cuando se valida la solicitud, Entonces se rechaza con `INVALID_PARAMETERS`

## Precondiciones

- Prueba de dominio sin servidor; hoy = `2026-11-16` [propuesto] con un reloj fijo inyectado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065002` [propuesto] | Base de cédula válida; termina en `002` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar la identificación | Rechaza con `InvalidDownloadRequestError` (la interfaz lo traduce a `422`) |

## Resultado esperado final

La identificación se rechaza por su terminación.

## Observaciones

—
