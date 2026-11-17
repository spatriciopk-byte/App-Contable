---
id: US-012
type: user-story
status: Draft
created: 2026-11-17
updated: 2026-11-17
repositories: [App-Contable]
invest: { met: 5, partial: 1, not_met: 0, total: 6 }
dor: { met: 4, partial: 1, not_met: 0, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-012: Nota de crédito (04): descarga, Excel y RIDE

## Descripción

**COMO** contador
**QUIERO** descargar también los comprobantes recibidos de tipo nota de crédito (04), con sus datos en el Excel del mes y su PDF
**PARA** tener completo el conjunto de comprobantes de un mes con el mismo mecanismo de las facturas.

## Contexto

Habilita el tipo `04` reutilizando la sesión ([US-005](../US-005-sesion-reutilizable-portal/README.md)), el listado ([US-006](../US-006-listado-claves-por-tipo/README.md)), la descarga ([US-007](../US-007-descarga-xml-por-clave/README.md)) y el ejecutor ([US-008](../US-008-ejecutor-real-conciliacion/README.md)), y agrega su manejador al registro de [US-009](../US-009-base-local-excel-factura/README.md) y [US-010](../US-010-ride-pdf-factura/README.md). Debe implementarse sin tocar esos flujos.

## Fuera de alcance

- El flujo genérico de sesión, listado, descarga de XML y conciliación: se reutiliza sin modificarlo.
- Los demás tipos de comprobante: cada uno tiene su propia historia.

## Reglas de negocio

- **BR-05:** Las notas de crédito reducen los totales: sus valores DEBEN mostrarse en negativo y DEBEN restar en los totales del Resumen. → verificado por AC-006

## Criterios de aceptación

- **AC-001 (Integraciones):** El sistema DEBE habilitar el tipo `04` (nota de crédito) en el registro de tipos del listado, con el valor de su selector en el portal, sin modificar el flujo de sesión, listado ni descarga. ← SRS-001 AC-003
- **AC-002 (Procesamiento de datos):** Para notas de crédito, los datos almacenados DEBEN coincidir con el XML. ← SRS-001 AC-007 (tipo 04)
- **AC-003 (Salidas del sistema):** El Excel mensual DEBE incluir los comprobantes `DESCARGADO` del tipo `04` en la hoja que corresponda según la sección 9.1. ← SRS-001 AC-009
- **AC-004 (Salidas del sistema):** El sistema DEBE generar el RIDE en PDF de cada comprobante `04` `DESCARGADO` con el contenido obligatorio de la ficha técnica. ← SRS-001 AC-008
- **AC-005 (Mantenibilidad):** Habilitar el tipo `04` DEBE lograrse solo registrando su manejador (lectura del XML, columnas y RIDE), sin modificar los flujos genéricos. ← ADR-007
- **AC-006 (Reglas de negocio):** Las notas de crédito DEBEN mostrar sus valores en negativo en el Excel y DEBEN restar en los totales del Resumen. ← SRS-001 AC-009 (BR-05)

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **SRS:** FR-007, FR-008 y FR-009 en el [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)

## Observaciones

- Dependencia: [US-010](../US-010-ride-pdf-factura/README.md) (marco de manejadores listo con factura).
- **Pendiente (bloquea Ready):** muestra anonimizada del XML y del RIDE de este tipo y confirmar que el portal lo ofrece en el listado.
