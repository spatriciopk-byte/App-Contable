---
id: TC-013
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-003
parent: US-002
created_by: "Patricio"
---
# TC-013 — Dado una cédula o RUC natural con dígito verificador inválido, Cuando se envía la solicitud, Entonces responde `422` `INVALID_PARAMETERS` sin opción de continuar

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Cédula | `1710034066` [propuesto] | Dígito verificador incorrecto |
| RUC natural | `1710034066001` [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba, una vez por identificación | Se completa el paso |
| 2 | Aplicación consumidora | Reintentar la misma solicitud | Vuelve a rechazarse; no hay parámetro para forzarla |

## Resultado esperado final

Cada petición responde `422`; el trabajo nunca se crea.

## Observaciones

No existe ningún indicador de «continuar de todos modos».
