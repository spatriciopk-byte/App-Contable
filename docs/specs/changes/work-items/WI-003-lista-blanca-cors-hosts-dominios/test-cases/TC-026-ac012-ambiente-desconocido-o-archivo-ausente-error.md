---
id: TC-026
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-012
parent: WI-003
created_by: "Patricio"
---
# TC-026 — Dado un ambiente desconocido o sin archivo, Cuando se carga la configuración, Entonces falla nombrando la variable o el archivo

## Precondiciones

- Carpeta temporal con los archivos `.env.<ambiente>` del caso y la lista blanca que apuntan (entorno de desarrollo, equipo local).
- No hay variables `SRI_DESCARGAS_*` definidas en el proceso.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_ENV` | `staging` [propuesto] | Ambiente desconocido |
| `SRI_DESCARGAS_ENV` | `qa` sin `.env.qa` | Archivo ausente |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar con `SRI_DESCARGAS_ENV=staging` | Falla con un mensaje en español que nombra `SRI_DESCARGAS_ENV` y los valores válidos (`dev`, `qa`, `prod`) |
| 2 | Sistema | Cargar con `SRI_DESCARGAS_ENV=qa` sin `.env.qa` | Falla con un mensaje en español que nombra `.env.qa` |

## Resultado esperado final

Un ambiente inválido impide el arranque.

## Observaciones

N/A
