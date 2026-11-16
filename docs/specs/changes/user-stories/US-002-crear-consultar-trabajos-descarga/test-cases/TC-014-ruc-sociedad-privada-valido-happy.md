---
id: TC-014
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-003
parent: US-002
created_by: "Patricio"
---
# TC-014 — Dado un RUC de sociedad privada con dígito verificador módulo 11 correcto, Cuando se valida, Entonces se acepta

## Precondiciones

- Sin servidor; datos sintéticos.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| RUC sociedad privada | `1790012344001` [propuesto] | Tercer dígito `9` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar el RUC | Se acepta |

## Resultado esperado final

El RUC es válido.

## Observaciones

—
