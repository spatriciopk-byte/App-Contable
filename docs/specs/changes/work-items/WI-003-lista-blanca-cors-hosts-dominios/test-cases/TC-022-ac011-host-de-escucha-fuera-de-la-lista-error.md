---
id: TC-022
type: test-case
status: Ready
test_type: [Unit, Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-011
parent: WI-003
created_by: "Patricio"
---
# TC-022 — Dado un host de escucha que no figura en `allowed_hosts`, Cuando se arranca el motor, Entonces termina con código 1 nombrando la variable y la lista

## Precondiciones

- Existe una carpeta temporal con un `config/allowlist.<ambiente>.toml` que se modifica en cada caso (entorno de desarrollo, equipo local).
- El servidor no está en ejecución.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_HOST` | `::1` [propuesto] | Local pero fuera de la lista del caso |
| `allowed_hosts` | `["127.0.0.1", "localhost"]` | Por defecto |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar con `SRI_DESCARGAS_HOST=::1` y la lista por defecto | Termina con código 1 |
| 2 | Sistema | Leer el mensaje | Está en español y nombra `SRI_DESCARGAS_HOST` y `[inbound] allowed_hosts` |
| 3 | Sistema | Comprobar que no se invocó `run_server` | El servidor no inicia |

## Resultado esperado final

Un host de escucha ausente de la lista impide el arranque.

## Observaciones

Reemplaza la validación transitoria de WI-002 (TC-017).
