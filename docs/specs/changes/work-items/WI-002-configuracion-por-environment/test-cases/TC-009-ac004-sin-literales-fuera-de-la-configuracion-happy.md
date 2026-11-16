---
id: TC-009
type: test-case
status: Obsolete
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-004
parent: WI-002
created_by: "Patricio"
---
# TC-009 — Dado el código de `src/`, Cuando se busca el host y el puerto por defecto, Entonces solo aparecen en la clase de configuración

## Precondiciones

- Repositorio con el código de `src/sri_descargas/`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| literales | `127.0.0.1` y `8765` | Valores por defecto |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Buscar los literales en `src/` fuera de `infrastructure/config/app_settings.py` | 0 coincidencias en código |
| 2 | Sistema | Revisar mensajes y descripción de la API | Toman host y puerto de la configuración |

## Resultado esperado final

Ningún módulo salvo la clase de configuración contiene los valores por defecto.

## Observaciones

Obsoleto desde WI-003 (AC-012): ningún valor de despliegue puede estar en el código, ni siquiera en la clase de configuración. Lo reemplaza WI-003/TC-028.
