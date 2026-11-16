---
id: TC-063
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-017
parent: US-002
created_by: "Patricio"
---
# TC-063 — Dado una solicitud sin `download_mode`, Cuando el ejecutor la recibe, Entonces el modo es `PENDING`

## Precondiciones

- Sin servidor; ejecutor simulado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| download_mode | ausente |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Iniciar el trabajo y leer el argumento recibido | `PENDING` |

## Resultado esperado final

El puerto nunca recibe un modo vacío.

## Observaciones

—
