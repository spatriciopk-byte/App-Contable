---
id: TC-046
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-013
parent: US-002
created_by: "Patricio"
---
# TC-046 — Dado las carpetas definidas por variable de entorno o argumento, Cuando arranca el servidor, Entonces usa esas carpetas

## Precondiciones

- Carpetas temporales de prueba existentes y escribibles.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Variables | `SRI_DESCARGAS_OUTPUT_DIR` y `SRI_DESCARGAS_LOGS_DIR` [propuesto] | Nombres del contrato técnico |
| Argumentos | `--output-dir` y `--logs-dir` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar con las variables | Arranca |
| 2 | Sistema | Arrancar con los argumentos | Arranca; el argumento prevalece sobre la variable |

## Resultado esperado final

El servidor arranca usando las carpetas indicadas.

## Observaciones

—
