---
id: TC-016
type: test-case
status: Obsolete
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-009
parent: WI-002
created_by: "Patricio"
---
# TC-016 — Dado un host local, Cuando se carga la configuración, Entonces se acepta

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.
- Se ejecuta desde una carpeta temporal sin otros archivos `.env`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| hosts válidos | `127.0.0.1`, `localhost`, `::1` | Locales |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar la configuración con cada host válido | Se acepta y `host` conserva el valor |

## Resultado esperado final

Los tres hosts locales son válidos.

## Observaciones

Obsoleto desde WI-003 (AC-011): la validación transitoria de host local se sustituyó por la lista `allowed_hosts`. Lo reemplazan WI-003/TC-021 y TC-023.
