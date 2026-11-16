---
id: TC-029
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-013
parent: WI-003
created_by: "Patricio"
---
# TC-029 — Dado el repositorio, Cuando se revisan los archivos de ambiente, Entonces están versionados, documentados y sin secretos

## Precondiciones

- Repositorio clonado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| archivos | `.env.dev`, `.env.qa`, `.env.prod`, `.env.laboratorio.ejemplo` | |
| prohibido en los tres de ambiente | `SRI_USUARIO`, `SRI_CLAVE` | Secretos de laboratorio |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Comprobar que los tres archivos de ambiente existen y no están ignorados por git | Versionables |
| 2 | Sistema | Buscar `SRI_USUARIO` y `SRI_CLAVE` en ellos | 0 coincidencias |
| 3 | Sistema | Comprobar que cada variable `SRI_DESCARGAS_*` lleva un comentario | Documentadas |
| 4 | Sistema | Comprobar que `.env` sigue ignorado y `.env.ejemplo` ya no existe | Cumple |

## Resultado esperado final

Los archivos de ambiente se versionan sin secretos y la plantilla de credenciales va aparte.

## Observaciones

N/A
