---
id: TC-012
type: test-case
status: Ready
test_type: [Unit, Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-006
parent: WI-003
created_by: "Patricio"
---
# TC-012 — Dado un `allowlist.toml` con sintaxis inválida, Cuando se intenta arrancar, Entonces termina con código 1 y un mensaje en español

## Precondiciones

- Existe una carpeta temporal con un `config/allowlist.<ambiente>.toml` que se modifica en cada caso (entorno de desarrollo, equipo local).
- El servidor no está en ejecución.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| contenido | `[cors` (corchete sin cerrar) [propuesto] | TOML inválido |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar la lista con el archivo inválido | Falla con un error de configuración en español que indica la línea |
| 2 | Sistema | Arrancar el motor con ese archivo | Termina con código 1 y no inicia el servidor |

## Resultado esperado final

Un TOML inválido impide el arranque.

## Observaciones

TC-031 de US-001 cubre archivo ausente, `*` en CORS y tipo incorrecto.
