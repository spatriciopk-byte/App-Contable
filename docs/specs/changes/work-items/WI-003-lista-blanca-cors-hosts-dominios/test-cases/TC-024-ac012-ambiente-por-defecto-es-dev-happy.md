---
id: TC-024
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-012
parent: WI-003
created_by: "Patricio"
---
# TC-024 — Dado que no se define `SRI_DESCARGAS_ENV`, Cuando se carga la configuración, Entonces se usa `.env.dev`

## Precondiciones

- Carpeta temporal con los archivos `.env.<ambiente>` del caso y la lista blanca que apuntan (entorno de desarrollo, equipo local).
- No hay variables `SRI_DESCARGAS_*` definidas en el proceso.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `.env.dev` | host `127.0.0.1`, puerto `8800` [propuesto] | Solo este archivo existe |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar la configuración sin `SRI_DESCARGAS_ENV` | Lee `.env.dev` |
| 2 | Sistema | Revisar el host y el puerto | `127.0.0.1` y `8800` |

## Resultado esperado final

Sin variable de ambiente rige `dev`.

## Observaciones

N/A
