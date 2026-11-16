---
id: TC-015
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-006
parent: WI-003
created_by: "Patricio"
---
# TC-015 — Dado un archivo al que le falta una sección o una clave, Cuando se carga, Entonces falla nombrando lo que falta

## Precondiciones

- Existe una carpeta temporal con un `config/allowlist.<ambiente>.toml` que se modifica en cada caso (entorno de desarrollo, equipo local).
- El servidor no está en ejecución.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| archivo | solo `[cors]` y `[inbound]` [propuesto] | Falta `[outbound]` |
| archivo | `[cors]` sin `allowed_origins` [propuesto] | Falta la clave |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar el archivo sin la sección `[outbound]` | Falla nombrando `[outbound]` |
| 2 | Sistema | Cargar el archivo con `[cors]` sin clave | Falla nombrando `[cors] allowed_origins` |

## Resultado esperado final

Una configuración incompleta no se completa con valores laxos por omisión.

## Observaciones

N/A
