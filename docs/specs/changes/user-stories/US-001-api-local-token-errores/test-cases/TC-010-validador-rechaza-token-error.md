---
id: TC-010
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
# TC-010 — Dado un validador que rechaza el token, Cuando el resultado es inválido, expirado o revocado, Entonces responde `401` con `TOKEN_INVALID`, `TOKEN_EXPIRED` o `TOKEN_REVOKED`

## Precondiciones

- Se registra un validador simulado que devuelve el resultado indicado.
- Existe una ruta protegida.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| resultado del validador | `INVALID`, `EXPIRED`, `REVOKED` | Uno por ejecución |
| Authorization | `Bearer abc` | Token cualquiera |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar la petición protegida con el validador en `INVALID` | Responde `401` con `TOKEN_INVALID` |
| 2 | Aplicación consumidora | Repetir con `EXPIRED` | Responde `401` con `TOKEN_EXPIRED` |
| 3 | Aplicación consumidora | Repetir con `REVOKED` | Responde `401` con `TOKEN_REVOKED` |

## Resultado esperado final

Cada resultado del validador se traduce a su código `401` correspondiente.

## Observaciones

N/A
