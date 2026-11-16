---
id: TC-021
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-011
parent: WI-003
created_by: "Patricio"
---
# TC-021 — Dado un host de escucha incluido en `allowed_hosts`, Cuando se arranca el motor, Entonces arranca

## Precondiciones

- Existe una carpeta temporal con un `config/allowlist.<ambiente>.toml` que se modifica en cada caso (entorno de desarrollo, equipo local).
- El servidor no está en ejecución.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_HOST` | `localhost` | Figura en la lista |
| `allowed_hosts` | `["127.0.0.1", "localhost"]` | Por defecto |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar la configuración y la lista con esos valores | La validación del host de escucha pasa |
| 2 | Sistema | Arrancar el motor (servidor simulado) | Se invoca `run_server` con `host = localhost` |

## Resultado esperado final

Un host de escucha de la lista permite el arranque.

## Observaciones

Reemplaza la validación transitoria de WI-002 (TC-016).
