---
id: TC-039
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-010
parent: US-002
created_by: "Patricio"
---
# TC-039 — Dado un trabajo `FAILED`, Cuando se consulta, Entonces `error` trae un `code` del catálogo y un `message` en español

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- El ejecutor simulado falla con cada código por separado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| code | `SRI_CREDENTIALS_REJECTED`, `SRI_UNAVAILABLE`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR`, `INTERNAL_ERROR` | Uno por ejecución |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Ejecutor | Fallar con cada código | El trabajo queda `FAILED` |
| 2 | Aplicación consumidora | Consultar el trabajo | `error.code` coincide y `error.message` está en español |

## Resultado esperado final

Cada fallo informa su código y un mensaje en español.

## Observaciones

—
