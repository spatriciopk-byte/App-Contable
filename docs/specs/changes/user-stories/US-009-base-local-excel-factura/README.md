---
id: US-009
type: user-story
status: Draft
created: 2026-11-17
updated: 2026-11-17
repositories: [App-Contable]
invest: { met: 4, partial: 2, not_met: 0, total: 6 }
dor: { met: 3, partial: 1, not_met: 1, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-009: Base local y Excel mensual con Factura (01) como primer tipo

## Descripción

**COMO** contador
**QUIERO** que los datos de cada factura descargada queden en una base local y en un Excel por mes
**PARA** revisar mis comprobantes y reutilizar los datos en otras aplicaciones contables, y poder sumar más tipos sin rehacer el sistema.

## Contexto

Materializa FR-007, FR-009 y FR-015 para el tipo `01`. Introduce el **registro de manejadores por tipo** (`VoucherHandler`): cada tipo aporta su lectura del XML, sus columnas del Excel y, en US-010, su RIDE; agregar un tipo es registrar un manejador ([ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)). Las hojas y columnas están en la sección 9.1 del [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md). El modelo detallado de la base local se documenta con `/design-define` antes de implementar.

## Fuera de alcance

- El PDF (RIDE): [US-010](../US-010-ride-pdf-factura/README.md).
- Los tipos 03, 04, 05 y 07: historias propias que agregan su manejador.
- Las hojas de otros tipos (Retenciones, Guías) más allá de su estructura vacía.

## Reglas de negocio

- **BR-02:** La misma clave de acceso NO DEBE descargarse ni registrarse dos veces para el mismo cliente. → verificado por AC-003

## Criterios de aceptación

- **AC-001 (Mantenibilidad):** El sistema DEBE resolver la lectura del XML y las columnas del Excel de cada tipo mediante un registro de manejadores por tipo, sin cadenas `if/elif`; agregar un tipo DEBE requerir solo registrar su manejador. ← ADR-007
- **AC-002 (Procesamiento de datos):** Para facturas, los datos almacenados (emisor, fechas, bases, IVA, total, detalle e impuestos) DEBEN coincidir con el XML. ← SRS-001 AC-007 (tipo 01)
- **AC-003 (Reglas de negocio):** La base local NO DEBE registrar dos veces la misma clave de un cliente. ← SRS-001 AC-004
- **AC-004 (Salidas del sistema):** El sistema DEBE generar un Excel por mes en `comprobantes_<identificación>_<AAAA-MM>.xlsx` con las hojas de la sección 9.1, cuyas filas correspondan a todos los comprobantes `DESCARGADO` del mes de emisión guardados en la base, y los no descargados con su motivo y mensaje del SRI en la hoja No descargados. ← SRS-001 AC-009, AC-014, AC-027
- **AC-005 (Flujos de proceso):** Si el Excel del mes está abierto o bloqueado, el sistema DEBE guardarlo como `comprobantes_<identificación>_<AAAA-MM>_<HHMMSS>.xlsx` e informar la ruta en el resumen del trabajo. ← SRS-001 AC-021
- **AC-006 (Seguridad):** La base local NO DEBE contener la clave del SRI ni el token. ← SRS-001 AC-018

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **SRS:** [9.1 Estructura de salida y formato del Excel](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)

## Observaciones

- **Pendiente (bloquea Ready):** documentar el modelo de la base local con `/design-define` (FR-007) y registrar el ADR de openpyxl.
- Dependencia: [US-008](../US-008-ejecutor-real-conciliacion/README.md).
