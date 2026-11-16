---
id: TC-037
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-009
parent: US-002
created_by: "Patricio"
---
# TC-037 — Dado un período sin comprobantes, Cuando el trabajo termina, Entonces el resumen informa totales en cero y `outcome` `COMPLETED`

## Precondiciones

- Sin servidor; ejecutor simulado sin claves.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Claves | 0 |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Ejecutor | Terminar sin claves | `COMPLETED`, `outcome` `COMPLETED` y todos los totales en 0 |

## Resultado esperado final

Un período vacío se considera completo.

## Observaciones

—
