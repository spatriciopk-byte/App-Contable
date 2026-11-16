---
id: TC-012
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-003
parent: US-002
created_by: "Patricio"
---
# TC-012 — Dado una cédula y un RUC de persona natural con dígito verificador correcto, Cuando se valida la identificación, Entonces se acepta

## Precondiciones

- Sin servidor; datos sintéticos, nunca identificaciones reales.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Cédula | `1710034065` [propuesto] | Módulo 10 |
| RUC persona natural | `1710034065001` [propuesto] | Cédula más `001` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar cada identificación | Ambas se aceptan |

## Resultado esperado final

Ambas identificaciones son válidas.

## Observaciones

—
