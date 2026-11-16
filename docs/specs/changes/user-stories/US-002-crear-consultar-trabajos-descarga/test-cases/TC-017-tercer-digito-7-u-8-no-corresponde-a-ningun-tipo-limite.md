---
id: TC-017
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: Low
criterion: AC-003
parent: US-002
created_by: "Patricio"
---
# TC-017 — Dado una identificación cuyo tercer dígito es 7 u 8, Cuando se valida, Entonces se rechaza porque no corresponde a ningún tipo de contribuyente

## Precondiciones

- Sin servidor; datos sintéticos.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Identificación | `1770034065` y `1780034065` [propuesto] | Tercer dígito `7` y `8` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar cada identificación | Ambas se rechazan |

## Resultado esperado final

Se rechazan.

## Observaciones

Regla derivada del algoritmo oficial del SRI; confirmar su alcance exacto al implementar TK-002.
