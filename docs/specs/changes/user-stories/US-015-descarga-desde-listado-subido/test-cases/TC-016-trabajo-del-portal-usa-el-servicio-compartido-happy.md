---
id: TC-016
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-27
perspective: Happy Path
priority: High
criterion: AC-007
parent: US-015
created_by: "Patricio"
---
# TC-016 — Dado un trabajo DOWNLOAD del portal, Cuando el ejecutor real tiene los listados, Entonces delega la descarga y la conciliación en DownloadFromListing sin cambiar su comportamiento

## Precondiciones

- Ejecutor real con dobles de sesión, listado y descarga.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Claves del listado | 3 claves válidas y 1 inválida [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Sistema | Ejecuta el trabajo del portal. | Abre la sesión solo para el listado y la cierra antes de descargar. |
| 2 | Sistema | Entrega las claves al servicio compartido. | El resumen y los estados por clave son los de siempre. |

## Resultado esperado final

Las pruebas del ejecutor real (selección por modo, avance, cancelación, errores de disco) pasan sin modificarse.

## Observaciones

La unicidad del código se verifica porque el ejecutor ya no contiene la selección, la descarga ni la conciliación.
