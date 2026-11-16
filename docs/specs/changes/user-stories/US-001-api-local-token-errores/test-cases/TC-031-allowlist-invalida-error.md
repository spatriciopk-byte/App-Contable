---
id: TC-031
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-001
parent: US-001
created_by: "Patricio"
---
# TC-031 — Dado un `config/allowlist.toml` ausente, inválido o con el valor `*`, Cuando se intenta arrancar el servidor, Entonces termina con código 1 y un mensaje en español que nombra la sección y la clave

## Precondiciones

- El servidor no está en ejecución (entorno de desarrollo, equipo local).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| archivo ausente | sin `config/allowlist.toml` | Caso 1 |
| valor `*` | `[cors] allowed_origins = ["*"]` | Caso 2 |
| tipo incorrecto | `[inbound] allowed_hosts = "localhost"` | Caso 3 |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar sin `config/allowlist.toml` | Termina con código 1 y un mensaje en español; no inicia el servidor |
| 2 | Sistema | Arrancar con `allowed_origins = ["*"]` | Termina con código 1 y un mensaje que nombra `[cors] allowed_origins` |
| 3 | Sistema | Arrancar con `allowed_hosts` como texto en lugar de lista | Termina con código 1 y un mensaje que nombra `[inbound] allowed_hosts` |

## Resultado esperado final

Una lista inválida impide el arranque y nunca se aplica una política más laxa por omisión.

## Observaciones

N/A
