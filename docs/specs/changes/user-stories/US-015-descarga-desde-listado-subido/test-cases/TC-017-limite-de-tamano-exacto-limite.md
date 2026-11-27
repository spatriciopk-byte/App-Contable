---
id: TC-017
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-27
perspective: Boundary
priority: High
criterion: AC-008
parent: US-015
created_by: "Patricio"
---
# TC-017 — Dado un límite de tamaño configurado, Cuando el archivo mide exactamente el límite o un byte más, Entonces el primero se acepta y el segundo responde 413 LISTING_TOO_LARGE

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.
- `SRI_DESCARGAS_LISTING_MAX_BYTES` pequeño para la prueba (por ejemplo 1000) [propuesto].

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | (a) listado de exactamente el límite; (b) listado de límite + 1 byte [propuesto] |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Sube el archivo del tamaño del límite. | Responde 202. |
| 2 | Aplicación consumidora | Sube el archivo de límite + 1 byte. | Responde 413 `LISTING_TOO_LARGE`; el mensaje indica el límite, no el tamaño recibido. |

## Resultado esperado final

El archivo que cabe se acepta y el que excede se rechaza sin crear trabajo.

## Observaciones

El valor por defecto es 5242880 bytes (5 MB).
