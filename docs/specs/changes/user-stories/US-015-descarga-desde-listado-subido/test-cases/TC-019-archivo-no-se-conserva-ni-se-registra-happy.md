---
id: TC-019
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-27
perspective: Happy Path
priority: High
criterion: AC-008
parent: US-015
created_by: "Patricio"
---
# TC-019 — Dado un listado válido procesado, Cuando termina el trabajo, Entonces el archivo no queda en disco y la bitácora no trae claves ni el RUC completo

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.
- Bitácora mensual en una carpeta temporal.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | Listado con 2 claves y receptor 1710034065 [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Sube el listado y espera a que el trabajo termine. | Trabajo COMPLETED. |
| 2 | Revisor | Busca archivos `.txt` en las carpetas de salida y lee la bitácora. | No hay copia del listado; la bitácora muestra la identificación parcialmente oculta y solo conteos. |

## Resultado esperado final

Ni el contenido del listado, ni sus claves, ni el RUC completo aparecen en la bitácora ni en disco.

## Observaciones

La identificación se enmascara siempre (17xxxxx065).
