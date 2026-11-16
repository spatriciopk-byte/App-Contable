---
id: TC-017
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-009
parent: US-001
created_by: "Patricio"
---
# TC-017 — Dado un nuevo `TokenValidator`, Cuando se registra en la aplicación en lugar del inicial, Entonces los endpoints usan el nuevo validador sin modificarse

## Precondiciones

- Se dispone de un validador alternativo que cumple el protocolo `TokenValidator`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| validador alternativo | Simulado, devuelve `EXPIRED` | Cumple `validate(token) -> TokenValidationResult` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Crear la aplicación con `create_app(validador_alternativo)` | La aplicación se crea sin cambios en rutas ni casos de uso |
| 2 | Aplicación consumidora | Enviar una petición protegida | Responde `401` con `TOKEN_EXPIRED`, resultado del nuevo validador |

## Resultado esperado final

El validador se sustituye solo registrando otra implementación.

## Observaciones

N/A
