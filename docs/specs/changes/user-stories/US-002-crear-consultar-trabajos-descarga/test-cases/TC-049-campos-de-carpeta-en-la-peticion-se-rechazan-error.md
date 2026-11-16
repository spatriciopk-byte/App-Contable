---
id: TC-049
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Error
priority: Medium
criterion: AC-013
parent: US-002
created_by: "Patricio"
---
# TC-049 — Dado un cuerpo con un campo de carpeta como `output_dir`, Cuando se envía el POST, Entonces responde `422` `INVALID_PARAMETERS`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2026-03-01` [propuesto] |  |
| date_to | `2026-03-31` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |
| output_dir | `C:\temp` [propuesto] | Campo no permitido |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba incluyendo `output_dir` | Se completa el paso |

## Resultado esperado final

Responde `422`; las carpetas solo se configuran al arrancar.

## Observaciones

—
