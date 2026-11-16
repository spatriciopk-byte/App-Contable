---
id: TC-056
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-015
parent: US-002
created_by: "Patricio"
---
# TC-056 — Dado una carpeta de logs configurada, Cuando el trabajo registra un paso, Entonces la bitácora se escribe en esa carpeta según ADR-005

## Precondiciones

- Carpeta de logs temporal.
- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `1710034065` [propuesto] |  |
| sri_password | `clave-ficticia` [propuesto] |  |
| date_from | `2026-03-01` [propuesto] |  |
| date_to | `2026-03-31` [propuesto] |  |
| voucher_types | `["01"]` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba | Se completa el paso |
| 2 | Sistema | Esperar a que termine | `COMPLETED` |

## Resultado esperado final

Existe la bitácora del mes dentro de la carpeta de logs configurada.

## Observaciones

Aquí solo se valida la ubicación; el contenido de la bitácora del bot llega con la descarga real.
