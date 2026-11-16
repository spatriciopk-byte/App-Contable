---
id: TC-014
type: test-case
status: Ready
test_type: [Manual]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-007
parent: WI-002
created_by: "Patricio"
---
# TC-014 — Dado el SRS-001, US-001 y sus casos de prueba, Cuando se revisan, Entonces reflejan que el host es configurable

## Precondiciones

- Entorno de desarrollo, equipo local; el servidor no está en ejecución al inicio.
- Se actúa como el operador del motor.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| documentos | SRS-001 (NFR-007), US-001 (AC-001), TC-001, TC-002 y TC-025 a TC-031 | |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Revisor | Leer NFR-007 del SRS-001 y AC-001 de US-001 | Ya no afirman un host fijo; mencionan `SRI_DESCARGAS_HOST` y la lista blanca |
| 2 | Revisor | Leer TC-001 y TC-002 de US-001 | Hablan de la configuración por defecto |

## Resultado esperado final

Las especificaciones vigentes no contradicen el host configurable.

## Observaciones

Manual por diseño: es una revisión de documentos.
