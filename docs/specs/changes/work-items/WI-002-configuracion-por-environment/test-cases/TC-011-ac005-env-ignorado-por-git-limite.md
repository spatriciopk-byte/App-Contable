---
id: TC-011
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: High
criterion: AC-005
parent: WI-002
created_by: "Patricio"
---
# TC-011 — Dado un `.env` real en la raíz, Cuando se consulta git, Entonces está ignorado y no se versiona

## Precondiciones

- Repositorio clonado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| archivo | `.env` | Datos locales |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Ejecutar `git check-ignore .env` | Devuelve la ruta (está ignorado) |
| 2 | Sistema | Comprobar que `.env` no figura entre los archivos versionados | No figura |

## Resultado esperado final

El `.env` real nunca se versiona.

## Observaciones

Complementa `security/CR-002`.
