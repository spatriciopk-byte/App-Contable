---
id: TC-042
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-011
parent: US-002
created_by: "Patricio"
---
# TC-042 — Dado un trabajo completado, Cuando se revisan los logs y las carpetas de salida, Entonces la clave no aparece en ningún archivo

## Precondiciones

- Servidor con carpetas de destino y de logs temporales.
- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `Cl4ve-F1ctic1a` [propuesto] |  |
| date_from | `2026-03-01` [propuesto] |  |
| date_to | `2026-03-31` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Sistema | Esperar a que el trabajo termine | `COMPLETED` |
| 3 | Sistema | Buscar la clave en todos los archivos de las dos carpetas y en los logs capturados | Sin coincidencias |

## Resultado esperado final

La clave no está en disco ni en logs.

## Observaciones

—
