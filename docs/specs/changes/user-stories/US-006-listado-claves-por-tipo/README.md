---
id: US-006
type: user-story
status: Ready
created: 2026-11-17
updated: 2026-11-17
repositories: [App-Contable]
invest: { met: 6, partial: 0, not_met: 0, total: 6 }
dor: { met: 5, partial: 0, not_met: 0, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-006: Listado de claves de acceso recibidas por tipo de comprobante

## Descripción

**COMO** aplicación consumidora del motor de descargas
**QUIERO** que el motor obtenga del portal el listado de comprobantes recibidos de cada mes y tipo seleccionado y extraiga sus claves de acceso
**PARA** saber qué comprobantes debe descargar, con un mecanismo que sirve igual para facturas que para cualquier otro tipo.

## Contexto

Materializa FR-003 y FR-004. El listado es **reutilizable por tipo**: un puerto parametrizado por `VoucherType` y un registro de tipos habilitados (valor del selector del portal y nombre) evitan ramas por tipo ([ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)). Al inicio solo está habilitado el código `01` (factura); habilitar otro tipo es registrarlo, sin tocar el flujo. Usa la sesión de [US-005](../US-005-sesion-reutilizable-portal/README.md). El formato del `.txt` observado (tabuladores, Latin-1, 12 columnas) está en [LAB-002](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md).

## Fuera de alcance

- Descargar los XML: [US-007](../US-007-descarga-xml-por-clave/README.md).
- La guía de remisión (06): el portal no la ofrece en el listado; queda diferida.

## Reglas de negocio

- **BR-02:** La misma clave de acceso NO DEBE descargarse ni registrarse dos veces para el mismo cliente. → verificado por AC-003
- **BR-03:** El período solicitado NO DEBE superar 12 meses ni incluir fechas posteriores a hoy; si incluye el mes en curso, la descarga NO DEBE pasar del día actual. → verificado por AC-001
- **BR-04:** El período se interpreta por mes de emisión: cada clave DEBE contarse, archivarse y aparecer en el Excel del mes de emisión que indica la propia clave (dígitos 1–8), sin importar en qué listado mensual apareció; una clave emitida fuera del rango pedido DEBE descargarse igualmente y contarse como «fuera del rango pedido». → verificado por AC-004

## Criterios de aceptación

- **AC-001 (Integraciones):** El sistema DEBE obtener del portal, mediante la sesión reutilizable, el listado `.txt` de comprobantes recibidos de cada mes y tipo seleccionado, recorriendo el período mes a mes y día a día sin pasar del día actual. ← SRS-001 AC-003
- **AC-002 (Salidas del sistema):** El sistema DEBE conservar cada listado tal como llegó en `<destino>\<identificación>\<AAAA-MM>\listados\`; para meses y tipos sin comprobantes DEBE registrar 0 y NO DEBE tratarlo como error. ← SRS-001 AC-003
- **AC-003 (Procesamiento de datos):** El sistema DEBE extraer las claves de acceso del listado, marcar como `INVÁLIDA` las que no tengan 49 dígitos o fallen el dígito verificador módulo 11, y registrar cada clave válida una sola vez. ← SRS-001 AC-004
- **AC-004 (Reglas de negocio):** El sistema DEBE determinar el mes de emisión de cada clave por sus dígitos 1–8 y registrarla en ese mes, sin importar en qué listado mensual apareció. ← SRS-001 AC-004 (BR-04)
- **AC-005 (Mantenibilidad):** El listado DEBE recibir el tipo de comprobante como parámetro (`VoucherType`) y resolver su configuración (valor del selector del portal) desde un registro de tipos habilitados; agregar un tipo DEBE requerir solo registrarlo, sin modificar el flujo. ← ADR-007
- **AC-006 (Reglas de negocio):** Mientras solo esté habilitado el tipo `01`, solicitar un tipo no habilitado DEBE rechazarse con un error claro en español, sin abrir el portal. ← ADR-007
- **AC-007 (Mantenibilidad):** El registro de tipos DEBE mapear el código del selector del portal (`1`, `2`, `3`, `4`, `6`) al `VoucherType` del SRI (`01`, `03`, `04`, `05`, `07`). ← LAB-002

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **Laboratorio:** [LAB-002](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md)
- **Decisión:** [ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)

## Observaciones

- **Resuelto:** [LAB-002](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md) confirmó el formato del listado y los filtros (año, mes, día y tipo, por fecha de emisión).
- **Códigos del portal:** el selector usa códigos propios (`1` factura, `2` liquidación de compra, `3` nota de crédito, `4` nota de débito, `6` retención) distintos de los del SRI (`01`, `03`, `04`, `05`, `07`); el registro de tipos DEBE mapear uno a otro. El listado tiene 12 columnas separadas por tabulaciones en Latin-1, con la clave en `CLAVE_ACCESO`.
- Dependencia: [US-005](../US-005-sesion-reutilizable-portal/README.md) (sesión del portal).
- Las pruebas usan listados grabados y anonimizados en `tests/integration/fixtures/`.
