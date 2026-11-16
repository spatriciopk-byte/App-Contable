---
id: TC-012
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
# TC-012 — Dado un validador que niega el permiso, Cuando el token no tiene permisos para la operación, Entonces responde `403` con `INSUFFICIENT_PERMISSIONS`

## Precondiciones

- Se registra un validador simulado.
- Existe una ruta protegida.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| resultado del validador | `INSUFFICIENT_PERMISSIONS` | Token válido pero sin permiso |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar la petición protegida | Responde `403` |
| 2 | Aplicación consumidora | Leer el cuerpo | Trae `error.code` igual a `INSUFFICIENT_PERMISSIONS` |

## Resultado esperado final

Código `403` y `error.code` igual a `INSUFFICIENT_PERMISSIONS`.

## Observaciones

N/A
