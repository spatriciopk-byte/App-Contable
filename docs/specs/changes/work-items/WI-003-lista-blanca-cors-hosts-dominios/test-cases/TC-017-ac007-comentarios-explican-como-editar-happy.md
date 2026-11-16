---
id: TC-017
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: Low
criterion: AC-007
parent: WI-003
created_by: "Patricio"
---
# TC-017 — Dado `config/allowlist.<ambiente>.toml`, Cuando se lee, Entonces cada lista lleva un comentario que explica cómo editarla

## Precondiciones

- Repositorio clonado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| secciones | `[cors]`, `[inbound]`, `[outbound]` | |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Leer el archivo como texto | Cada una de las tres secciones tiene al menos un comentario `#` inmediatamente antes o dentro de ella |
| 2 | Sistema | Revisar el texto de los comentarios | Explican qué controla la lista y cómo agregar o quitar una entrada |
| 3 | Sistema | Revisar el comentario de `[cors]` en los tres archivos | Indica que, para otro dominio o sitio, hay que agregar su origen en `allowed_origins` |

## Resultado esperado final

Cualquier operador puede editar las listas sin leer el código.

## Observaciones

N/A
