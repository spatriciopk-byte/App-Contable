---
id: TC-019
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-004
parent: US-002
created_by: "Patricio"
---
# TC-019 — Dado un cuerpo sin `voucher_types` o con lista vacía, Cuando se envía, Entonces responde `422` y no se descargan todos los tipos por defecto

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- El ejecutor simulado cuenta sus invocaciones.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| voucher_types | ausente, `[]` y `null` [propuesto] | Una por ejecución |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba omitiendo el campo, con `[]` y con `null` | Se completa el paso |
| 2 | Sistema | Consultar el contador del ejecutor | Cero invocaciones |

## Resultado esperado final

Cada petición responde `422` `INVALID_PARAMETERS`; no se crea trabajo ni se asume «todos».

## Observaciones

—
