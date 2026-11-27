---
id: TC-003
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-27
perspective: Happy Path
priority: High
criterion: AC-002
parent: US-015
created_by: "Patricio"
---
# TC-003 — Dado un listado con claves de febrero y marzo y de facturas y notas de crédito, Cuando se envía, Entonces el trabajo toma el período y los tipos de las propias claves

## Precondiciones

- API local en 127.0.0.1:8765 (entorno de desarrollo) con el web service del SRI simulado; token Bearer cualquiera no vacío.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | 3 filas: factura de febrero, factura de marzo y nota de crédito de marzo, receptor 1710034065 [propuesto] | Claves con dígito verificador válido |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Aplicación consumidora | Envía el listado. | Responde 202. |
| 2 | Aplicación consumidora | Consulta GET /v1/downloads/{job_id}. | Muestra `kind` LISTING, `voucher_types` ["01","04"] y el rango desde la fecha de emisión más antigua hasta la más reciente. |

## Resultado esperado final

El trabajo `LISTING` trae el rango y los tipos derivados de las claves, sin pedir fechas ni tipos en la petición.

## Observaciones

El período no se recorta al día actual.
