---
id: TC-013
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-27
perspective: Happy Path
priority: High
criterion: AC-006
parent: US-015
created_by: "Patricio"
---
# TC-013 — Dado un listado ya descargado, Cuando se sube de nuevo con PENDING, Entonces no vuelve a consultar al SRI las claves con su XML en disco

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.
- Un primer trabajo `LISTING` COMPLETED con 2 claves y sus XML guardados.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | El mismo listado [propuesto] |  |
| download_mode | PENDING |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Sube de nuevo el mismo listado. | Responde 202. |
| 2 | Sistema | Selecciona las claves según el modo. | No consulta ninguna clave. |

## Resultado esperado final

Trabajo COMPLETED sin consultas al web service; el resumen cuenta las 2 claves como descargadas.

## Observaciones

Misma reanudación por clave que el trabajo de descarga (US-008).
