---
id: TC-016
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: Medium
criterion: AC-003
parent: US-002
created_by: "Patricio"
---
# TC-016 — Dado un RUC de sociedad privada o pública con dígito verificador incorrecto, Cuando se valida, Entonces se rechaza

## Precondiciones

- Sin servidor; datos sintéticos.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| RUC privada | `1790012343001` [propuesto] | Dígito incorrecto |
| RUC pública | `1760002530001` [propuesto] | Dígito incorrecto |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar cada RUC | Ambos se rechazan con `InvalidDownloadRequestError` |

## Resultado esperado final

Ninguno de los dos RUC se acepta.

## Observaciones

—
