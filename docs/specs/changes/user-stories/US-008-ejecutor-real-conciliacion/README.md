---
id: US-008
type: user-story
status: Draft
created: 2026-11-17
updated: 2026-11-17
repositories: [App-Contable]
invest: { met: 4, partial: 2, not_met: 0, total: 6 }
dor: { met: 3, partial: 2, not_met: 0, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-008: Ejecutor real de descargas: conciliación, reanudación y modos

## Descripción

**COMO** aplicación consumidora del motor de descargas
**QUIERO** que los trabajos de descarga se ejecuten de verdad (listado, XML y conciliación) y puedan reanudarse, en el modo de descarga elegido
**PARA** completar una descarga de facturas de punta a punta, repetirla sin duplicar y traer solo lo que falta.

## Contexto

Conecta la sesión ([US-005](../US-005-sesion-reutilizable-portal/README.md)), el listado ([US-006](../US-006-listado-claves-por-tipo/README.md)) y la descarga del XML ([US-007](../US-007-descarga-xml-por-clave/README.md)) detrás del puerto `JobRunner`, en lugar del ejecutor simulado de [US-002](../US-002-crear-consultar-trabajos-descarga/README.md). Materializa FR-010, FR-011, FR-017, FR-019 y FR-026. **Con esta historia la descarga de facturas (`01`) funciona de punta a punta**; los demás tipos se habilitan después sin cambiar el ejecutor.

## Fuera de alcance

- Base local, Excel y PDF: [US-009](../US-009-base-local-excel-factura/README.md) y siguientes.
- Los tipos distintos de `01`: historias propias.

## Reglas de negocio

- **BR-01:** El sistema DEBE procesar un solo cliente por trabajo y un solo trabajo a la vez, y NO DEBE guardar sus credenciales; la aplicación consumidora DEBE enviarlas en cada trabajo. → verificado por AC-009
- **BR-02:** La misma clave de acceso NO DEBE descargarse ni registrarse dos veces para el mismo cliente. → verificado por AC-003
- **BR-04:** El período se interpreta por mes de emisión: cada clave DEBE contarse, archivarse y aparecer en el Excel del mes de emisión que indica la propia clave (dígitos 1–8), sin importar en qué listado mensual apareció; una clave emitida fuera del rango pedido DEBE descargarse igualmente y contarse como «fuera del rango pedido». → verificado por AC-005

## Criterios de aceptación

- **AC-001 (Integraciones):** El sistema DEBE ejecutar los trabajos con un ejecutor real que implemente el puerto `JobRunner`, sin modificar los endpoints, y conservar el ejecutor simulado como alternativa para pruebas. ← SRS-001 AC-028
- **AC-002 (Flujos de proceso):** El sistema DEBE asignar a cada clave del listado un estado final (`DESCARGADO`, `NO_AUTORIZADO`, `FALTANTE` con motivo o `INVÁLIDA`), de modo que descargados + no autorizados + faltantes igualen el total de claves válidas. ← SRS-001 AC-010, AC-016
- **AC-003 (Flujos de proceso):** El sistema DEBE reanudar por clave: al repetir un cliente, con el mismo u otro rango que lo incluya, DEBE descargar solo lo pendiente según el modo y NO DEBE duplicar comprobantes. ← SRS-001 AC-011
- **AC-004 (Reglas de negocio):** El sistema DEBE aplicar `download_mode`: `PENDING` consulta claves nuevas y `FALTANTE`; `FAILED_ONLY` solo `FALTANTE` y `NO_AUTORIZADO`; `ALL` todas las válidas; las claves `INVÁLIDA` no se consultan en ningún modo. ← SRS-001 AC-034
- **AC-005 (Reglas de negocio):** El sistema DEBE descargar y contar como «fuera del rango pedido» las claves emitidas fuera del rango solicitado, guardándolas en su mes de emisión. ← SRS-001 AC-004 (BR-04)
- **AC-006 (Salidas del sistema):** Al terminar, el sistema DEBE informar el resultado como estado final del trabajo (`COMPLETED`, `COMPLETED_WITH_MISSING`, `FAILED` o `CANCELLED`) con el resumen de conciliación y los no descargados con su motivo y mensaje del SRI. ← SRS-001 AC-026, AC-027
- **AC-007 (Fiabilidad):** Ante una cancelación o un error de escritura, las claves ya descargadas DEBEN quedar `DESCARGADO`, el navegador DEBE cerrarse y el trabajo DEBE terminar en `CANCELLED` o `FAILED` con `STORAGE_ERROR`. ← SRS-001 AC-023
- **AC-008 (Integraciones):** El estado real de las claves DEBE alimentar el reintento de US-003, que solo consulta las claves `FALTANTE` sin abrir el portal ni pedir la clave del SRI. ← SRS-001 AC-033
- **AC-009 (Seguridad):** El ejecutor NO DEBE guardar la clave del SRI al terminar y DEBE registrar cada paso en la bitácora. ← SRS-001 AC-018, AC-013

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **Contrato:** [API-001: trabajos de descarga](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md) · [FL-001: ciclo de vida](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)

## Observaciones

- Dependencias: [US-005](../US-005-sesion-reutilizable-portal/README.md) y [US-006](../US-006-listado-claves-por-tipo/README.md) (aún `Draft` por LAB-002), [US-007](../US-007-descarga-xml-por-clave/README.md).
- El estado de las claves vive en memoria hasta que la base local ([US-009](../US-009-base-local-excel-factura/README.md)) lo persista.
