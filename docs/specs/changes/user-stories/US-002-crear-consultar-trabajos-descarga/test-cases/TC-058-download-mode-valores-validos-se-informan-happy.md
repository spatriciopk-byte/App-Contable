---
id: TC-058
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-016
parent: US-002
created_by: "Patricio"
---
# TC-058 — Dado `FAILED_ONLY` o `ALL`, Cuando se crea el trabajo, Entonces el trabajo informa ese modo

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| download_mode | `FAILED_ONLY` y `ALL` | Uno por ejecución |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba con cada modo | Se completa el paso |
| 2 | Aplicación consumidora | Consultar el trabajo | Informa el modo enviado |

## Resultado esperado final

Cada trabajo informa su modo.

## Observaciones

—
