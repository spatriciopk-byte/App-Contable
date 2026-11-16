---
id: TC-016
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-008
parent: US-001
created_by: "Patricio"
---
# TC-016 — Dado un token enviado en la petición, Cuando se procesa la autenticación y se responde, Entonces el token no aparece en logs ni en respuestas

## Precondiciones

- Se captura el registro (`caplog`) a nivel `DEBUG`.
- Existe una ruta protegida y un validador que rechaza el token.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| token | `token-secreto-xyz` [propuesto] | Valor reconocible para buscarlo |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar la petición con `Authorization: Bearer token-secreto-xyz` (con resultado exitoso y con rechazo) | Se obtiene la respuesta |
| 2 | Sistema | Buscar el token en el cuerpo de la respuesta y en todos los registros capturados | No aparece en ninguno |

## Resultado esperado final

El token nunca se escribe en logs ni en respuestas.

## Observaciones

N/A
