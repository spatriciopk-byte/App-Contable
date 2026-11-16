---
id: TC-005
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-002
parent: US-002
created_by: "Patricio"
---
# TC-005 — Dado una fecha con formato distinto de `AAAA-MM-DD` o inexistente en el calendario, Cuando se envía la solicitud, Entonces responde `422` `INVALID_PARAMETERS`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Hoy = `2026-11-16` [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| date_from | `2026/03/01`, `01-03-2026`, `2026-3-1`, `2026-02-30` [propuesto] | Una por ejecución |
| date_to | `2026-03-31` |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba, una vez por cada fecha | Se completa el paso |
| 2 | Sistema | Validar el período | Rechaza en la regla 1 del período |

## Resultado esperado final

Cada petición responde `422` `INVALID_PARAMETERS`; no se crea trabajo.

## Observaciones

El año bisiesto (`2028-02-29` válido, `2026-02-29` inexistente) se cubre en las pruebas unitarias.
