---
id: TC-023
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-012
parent: US-001
created_by: "Patricio"
---
# TC-023 — Dado todos los endpoints registrados, Cuando se compara con el manual de uso y con OpenAPI, Entonces cada endpoint figura en el manual y tiene resumen, descripción, modelo y ejemplo

## Precondiciones

- El manual existe en `docs/manual-api/README.md`.
- La aplicación está creada con todas sus rutas.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| endpoints | Todas las operaciones descubiertas desde la aplicación | Se descubren automáticamente |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Listar las operaciones registradas y buscar `` `MÉTODO /ruta` `` en el manual | Todas aparecen |
| 2 | Sistema | Revisar `/openapi.json` | Cada operación tiene resumen, descripción y, si responde con cuerpo, modelo y ejemplo |

## Resultado esperado final

Ningún endpoint queda sin documentar en el manual ni en OpenAPI.

## Observaciones

Se verifica con las pruebas de `api/CR-004` y `api/CR-006`.
