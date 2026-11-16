---
id: TC-005
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-003
parent: US-001
created_by: "Patricio"
---
# TC-005 — Dado una ruta protegida y un token no vacío, Cuando se envía `Authorization: Bearer <token>`, Entonces la petición es aceptada

## Precondiciones

- Existe al menos una ruta protegida registrada (en US-001 se prueba con una ruta de prueba; desde US-002, `POST /v1/downloads`).
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Authorization | `Bearer token-de-prueba-123` [propuesto] | Cualquier cadena no vacía es válida en esta versión |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar una petición a la ruta protegida con `Authorization: Bearer token-de-prueba-123` | La petición es atendida (no responde `401` ni `403`) |

## Resultado esperado final

La ruta protegida responde con su resultado normal.

## Observaciones

Hasta US-002 la ruta protegida es una ruta de prueba agregada por la propia prueba.
