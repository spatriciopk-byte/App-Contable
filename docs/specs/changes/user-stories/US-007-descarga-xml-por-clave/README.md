---
id: US-007
type: user-story
status: Ready
created: 2026-11-17
updated: 2026-11-17
repositories: [App-Contable]
invest: { met: 6, partial: 0, not_met: 0, total: 6 }
dor: { met: 5, partial: 0, not_met: 0, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-007: Descarga y guardado del XML autorizado por clave de acceso

## Descripción

**COMO** aplicación consumidora del motor de descargas
**QUIERO** que el motor obtenga del web service público del SRI el XML autorizado de cada clave y lo guarde en la carpeta del mes de emisión
**PARA** tener los comprobantes originales a mano, con el motivo de cada clave que no se pudo descargar, sin importar el tipo de comprobante.

## Contexto

Materializa FR-005, FR-006, FR-014, FR-016 y FR-020. Es **independiente del tipo**: el web service de autorización responde igual para cualquier clave, así que un solo descargador sirve a facturas, notas y retenciones. El cliente SOAP propio (httpx + lxml) está decidido en [ADR-004](../../../../adr/ADR-004-cliente-soap-propio-httpx-lxml.md) y validado en [LAB-001](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md). No usa el portal ni la clave del SRI: es la misma consulta que usará el reintento de [US-003](../US-003-cancelar-reintentar-trabajos/README.md).

## Fuera de alcance

- Decidir qué claves se consultan y conciliar los estados: [US-008](../US-008-ejecutor-real-conciliacion/README.md).
- Interpretar el XML para la base local y el Excel: [US-009](../US-009-base-local-excel-factura/README.md).

## Reglas de negocio

- **BR-02:** La misma clave de acceso NO DEBE descargarse ni registrarse dos veces para el mismo cliente. → verificado por AC-005
- **BR-04:** El período se interpreta por mes de emisión: cada clave DEBE contarse, archivarse y aparecer en el Excel del mes de emisión que indica la propia clave (dígitos 1–8), sin importar en qué listado mensual apareció; una clave emitida fuera del rango pedido DEBE descargarse igualmente y contarse como «fuera del rango pedido». → verificado por AC-002

## Criterios de aceptación

- **AC-001 (Integraciones):** El sistema DEBE obtener del web service de autorización del SRI el XML autorizado de una clave válida, sin iniciar sesión en el portal. ← SRS-001 AC-005
- **AC-002 (Procesamiento de datos):** El sistema DEBE guardar cada XML en `<destino>\<identificación>\<AAAA-MM>\xml\<clave>.xml`, según el mes de emisión de la clave, con la autorización completa (estado, número, fecha, ambiente) y el comprobante dentro. ← SRS-001 AC-006
- **AC-003 (Reglas de negocio):** El sistema DEBE marcar como `NO_AUTORIZADO`, con el estado del SRI, la clave cuyo estado no sea `AUTORIZADO`, salvo que el SRI responda `RECHAZADA` con el mensaje de identificador `80`, que DEBE quedar `FALTANTE` con motivo `FUERA_DE_RANGO`. ← SRS-001 AC-014, AC-027
- **AC-004 (Salidas del sistema):** Para toda clave que no quede `DESCARGADO`, el sistema DEBE conservar el mensaje del SRI (identificador, mensaje e información adicional) para mostrarlo en el resumen del trabajo. ← SRS-001 AC-027
- **AC-005 (Procesamiento de datos):** Si en `xml\` ya existe el XML de una clave que no figura como `DESCARGADO`, el sistema DEBE validarlo y registrarlo sin consultar el web service; si no es un XML autorizado válido, DEBE descargarlo de nuevo. ← SRS-001 AC-022
- **AC-006 (Fiabilidad):** Ante tiempo agotado, redirecciones, errores 5xx o 429, el sistema DEBE reintentar cada clave como máximo 6 veces con esperas crecientes de 1 a 32 s y, agotados los reintentos, dejarla `FALTANTE`, con concurrencia limitada. ← SRS-001 AC-017
- **AC-007 (Mantenibilidad):** El descargador DEBE funcionar para cualquier tipo de comprobante sin ramas por tipo. ← ADR-007
- **AC-008 (Seguridad):** Las consultas salientes DEBEN limitarse a los dominios de la lista blanca. ← ADR-011

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **Laboratorio:** [LAB-001: Web service de autorización](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md)
- **Decisión:** [ADR-004](../../../../adr/ADR-004-cliente-soap-propio-httpx-lxml.md) · [ADR-011](../../../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md)

## Observaciones

- Dependencia: [US-003](../US-003-cancelar-reintentar-trabajos/README.md) (puerto `KeyStateRepository` y el reintento, ya implementados).
- Las pruebas usan respuestas grabadas del SRI y HTTP simulado (`respx`), anonimizadas.
