---
id: US-010
type: user-story
status: Draft
created: 2026-11-17
updated: 2026-11-17
repositories: [App-Contable]
invest: { met: 5, partial: 1, not_met: 0, total: 6 }
dor: { met: 3, partial: 1, not_met: 1, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-010: RIDE en PDF de la factura (01)

## Descripción

**COMO** contador
**QUIERO** obtener un PDF (RIDE) por cada factura descargada
**PARA** revisar y archivar la representación impresa legible de cada comprobante.

## Contexto

Materializa FR-008 para el tipo `01`: agrega al manejador de factura de [US-009](../US-009-base-local-excel-factura/README.md) su renderizador de RIDE. El contenido obligatorio sale de la ficha técnica de comprobantes electrónicos del SRI. Generación con ReportLab y python-barcode; su ADR se registra al implementar.

## Fuera de alcance

- El RIDE de los demás tipos: cada historia de tipo lo agrega.
- Reimprimir con un diseño personalizado.

## Criterios de aceptación

- **AC-001 (Salidas del sistema):** El sistema DEBE generar un PDF por cada factura `DESCARGADO` en `<destino>\<identificación>\<AAAA-MM>\pdf\<clave>.pdf`. ← SRS-001 AC-008
- **AC-002 (Salidas del sistema):** El PDF DEBE contener los datos obligatorios de la ficha técnica para la factura, verificados con una lista de chequeo contra un RIDE real anonimizado, incluido el código de barras de la clave de acceso. ← SRS-001 AC-008
- **AC-003 (Reglas de negocio):** El sistema NO DEBE generar PDF para claves `NO_AUTORIZADO` ni `FALTANTE`. ← SRS-001 AC-014
- **AC-004 (Mantenibilidad):** El renderizador DEBE registrarse como parte del manejador del tipo `01`, sin ramas por tipo en el flujo de generación. ← ADR-007
- **AC-005 (Seguridad):** Los comprobantes de prueba DEBEN estar anonimizados; NO DEBE versionarse ningún comprobante real. ← AGENTS.md (LOPDP)

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **SRS:** FR-008 en el [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)

## Observaciones

- **Pendiente (bloquea Ready):** registrar el ADR de ReportLab + python-barcode y la versión de la ficha técnica; conseguir un RIDE real anonimizado de factura para la lista de chequeo.
- Dependencia: [US-009](../US-009-base-local-excel-factura/README.md).
