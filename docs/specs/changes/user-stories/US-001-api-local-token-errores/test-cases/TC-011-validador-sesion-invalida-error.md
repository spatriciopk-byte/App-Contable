---
id: TC-011
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-005
parent: US-001
created_by: "Patricio"
---
# TC-011 — Dado un validador que rechaza la sesión, Cuando la sesión es inválida o expiró, Entonces responde `401` con `SESSION_INVALID` o `SESSION_EXPIRED`

## Precondiciones

- Se registra un validador simulado.
- Existe una ruta protegida.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| resultado del validador | `SESSION_INVALID`, `SESSION_EXPIRED` | La sesión es la de la aplicación que emitió el token, no la del SRI |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar la petición protegida con el validador en `SESSION_INVALID` | Responde `401` con `SESSION_INVALID` |
| 2 | Aplicación consumidora | Repetir con `SESSION_EXPIRED` | Responde `401` con `SESSION_EXPIRED` |

## Resultado esperado final

Los errores de sesión responden `401` con su código.

## Observaciones

N/A
