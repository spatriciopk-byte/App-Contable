---
id: TC-006
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-003
parent: US-001
created_by: "Patricio"
---
# TC-006 — Dado una ruta protegida, Cuando se envía la petición sin cabecera `Authorization`, Entonces responde `401` con el código `TOKEN_MISSING`

## Precondiciones

- Existe al menos una ruta protegida registrada.
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Authorization | (ausente) | Sin credenciales |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar la petición sin `Authorization` | Responde `401` |
| 2 | Aplicación consumidora | Leer el cuerpo | Es `{"error": {"code": "TOKEN_MISSING", "message": "..."}}` con mensaje en español |

## Resultado esperado final

Código `401` y `error.code` igual a `TOKEN_MISSING`.

## Observaciones

N/A
