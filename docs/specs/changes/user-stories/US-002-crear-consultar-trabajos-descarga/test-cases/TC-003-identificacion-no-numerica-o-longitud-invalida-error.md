---
id: TC-003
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
# TC-003 — Dado una identificación con letras o de 9, 11 o 12 dígitos, Cuando se envía la solicitud, Entonces responde `422` `INVALID_PARAMETERS`

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- Ejecutor simulado instrumentado para contar invocaciones.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| identification | `17100340A5`, `171003406`, `17100340651`, `171003406500` [propuesto] | Una por ejecución |
| Resto de campos | Válidos |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba, una vez por cada identificación inválida | Se completa el paso |
| 2 | Sistema | Validar la solicitud | Rechaza antes de crear el trabajo |

## Resultado esperado final

Cada petición responde `422` con `code = INVALID_PARAMETERS`; no se crea ningún trabajo.

## Observaciones

El mensaje de error está en español y no repite la clave.
