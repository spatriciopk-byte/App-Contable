---
id: TC-010
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-005
parent: WI-002
created_by: "Patricio"
---
# TC-010 — Dado `.env.ejemplo` versionado, Cuando se lee, Entonces documenta cada variable del motor con su valor por defecto

## Precondiciones

- Repositorio clonado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| variables | `SRI_DESCARGAS_HOST`, `SRI_DESCARGAS_PORT` | Las del motor |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Comprobar que `.env.ejemplo` está versionado | Está en el índice de git |
| 2 | Sistema | Leer `.env.ejemplo` | Contiene ambas variables con su valor por defecto (`127.0.0.1` y `8765`) y un comentario |

## Resultado esperado final

`.env.ejemplo` documenta todas las variables del motor.

## Observaciones

Las credenciales de laboratorio (`SRI_USUARIO`, `SRI_CLAVE`) siguen documentadas en el mismo archivo.
