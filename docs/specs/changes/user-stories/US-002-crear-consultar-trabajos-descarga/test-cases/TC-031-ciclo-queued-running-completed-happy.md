---
id: TC-031
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-008
parent: US-002
created_by: "Patricio"
---
# TC-031 — Dado un trabajo creado, Cuando el ejecutor lo inicia y lo termina, Entonces recorre `QUEUED`, `RUNNING` y `COMPLETED`

## Precondiciones

- Sin servidor; ciclo de vida del trabajo con reloj fijo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Estados | `QUEUED`, `RUNNING`, `COMPLETED` | En ese orden |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Crear el trabajo | `QUEUED` |
| 2 | Ejecutor | Iniciar | `RUNNING` y `started_at` asignado |
| 3 | Ejecutor | Terminar | `COMPLETED` y `finished_at` asignado |

## Resultado esperado final

El trabajo queda `COMPLETED`.

## Observaciones

—
