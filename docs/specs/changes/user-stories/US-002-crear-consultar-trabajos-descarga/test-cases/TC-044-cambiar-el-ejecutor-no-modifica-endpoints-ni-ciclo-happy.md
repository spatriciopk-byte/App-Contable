---
id: TC-044
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-012
parent: US-002
created_by: "Patricio"
---
# TC-044 — Dado dos implementaciones distintas del puerto de ejecución, Cuando se sustituye una por otra, Entonces los endpoints y el ciclo de vida funcionan igual sin cambios

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Dos ejecutores de prueba con resultados distintos (uno termina bien, otro falla).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Ejecutores | A (`COMPLETED`) y B (`FAILED`) |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar con el ejecutor A y crear un trabajo | Termina `COMPLETED` |
| 2 | Sistema | Arrancar con el ejecutor B y crear un trabajo | Termina `FAILED` |

## Resultado esperado final

Solo cambia el resultado; el código de endpoints y casos de uso es el mismo.

## Observaciones

—
