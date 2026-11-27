---
id: TC-014
type: test-case
status: Ready
test_type: [Unit, Integration]
created: 2026-11-27
perspective: Boundary
priority: High
criterion: AC-006
parent: US-015
created_by: "Patricio"
---
# TC-014 — Dado una clave descargada cuyo XML ya no está en disco, Cuando se sube el listado con PENDING o ALL, Entonces solo esa clave se descarga de nuevo

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.
- Un trabajo `LISTING` COMPLETED con 2 claves; se borra el XML de una de ellas.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | El mismo listado [propuesto] |  |
| download_mode | PENDING y luego ALL | Dos corridas |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Sube el listado con PENDING. | Consulta solo la clave sin XML. |
| 2 | Aplicación consumidora | Borra otra vez un XML y sube con ALL. | Consulta solo la clave sin XML; la que tiene XML válido se reutiliza. |

## Resultado esperado final

Solo las claves sin XML válido se consultan; los XML válidos se reutilizan.

## Observaciones

El estado por clave vive en memoria; el XML en disco manda (WI-009).
