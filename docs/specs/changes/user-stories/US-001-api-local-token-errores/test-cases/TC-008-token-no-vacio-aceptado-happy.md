---
id: TC-008
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-004
parent: US-001
created_by: "Patricio"
---
# TC-008 — Dado el validador inicial, Cuando se recibe cualquier token no vacío, Entonces el resultado es válido y la petición continúa

## Precondiciones

- Está registrado `AnyTokenValidator` (el validador por defecto).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| token | `abc`, `token-de-prueba`, 500 caracteres, `con espacios internos` [propuesto] | Cadenas no vacías |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Invocar `validate` con cada token | Devuelve `VALID` en todos los casos |
| 2 | Aplicación consumidora | Enviar una petición protegida con cada token como Bearer | Ninguna responde `401` ni `403` |

## Resultado esperado final

Cualquier token no vacío es aceptado en esta versión.

## Observaciones

N/A
