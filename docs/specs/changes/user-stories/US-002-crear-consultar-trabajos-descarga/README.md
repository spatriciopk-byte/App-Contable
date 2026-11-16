---
id: US-002
type: user-story
status: Ready
created: 2026-11-16
updated: 2026-11-16
repositories: [App-Contable]
invest: { met: 6, partial: 0, not_met: 0, total: 6 }
dor: { met: 5, partial: 0, not_met: 0, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-002: Crear y consultar trabajos de descarga

## Descripción

**COMO** aplicación consumidora del motor de descargas
**QUIERO** crear un trabajo de descarga con los datos de un cliente y consultar su estado y progreso
**PARA** obtener los comprobantes recibidos de un período sin quedarme esperando una sola petición larga.

## Contexto

La descarga dura minutos y puede esperar a que una persona resuelva un captcha, por eso el trabajo es
asíncrono ([ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md)). Esta historia entrega el **ciclo de
vida del trabajo** y su API; la descarga real (portal, web service, Excel, PDF) se implementa en historias
posteriores y se conecta mediante un puerto de ejecución, por lo que aquí se prueba con una implementación
simulada ([ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)). Depende de
[US-001](../US-001-api-local-token-errores/README.md) (servidor, token y errores).

## Fuera de alcance

- Cancelar y reintentar trabajos: [US-003](../US-003-cancelar-reintentar-trabajos/README.md).
- La descarga real de comprobantes (inicio de sesión en el portal, listados, XML, RIDE, Excel): historias posteriores del SRS-001. Esas historias recorrerán el período mes a mes y día a día, sin pasar del día actual.
- Persistir los trabajos entre reinicios del servidor: el estado del trabajo vive en memoria; el estado por clave sí persiste (SRS-001, sección 9).

## Reglas de negocio

- **BR-01:** El sistema DEBE procesar un solo cliente por trabajo y un solo trabajo a la vez, y NO DEBE guardar las credenciales del cliente → verificado por AC-005 y AC-011
- **BR-03:** El período solicitado NO DEBE superar 12 meses ni incluir fechas posteriores a hoy; si el período incluye el mes actual, la descarga NO DEBE pasar del día actual → verificado por AC-002 y AC-014

## Criterios de aceptación

- **AC-001 (Casos de uso):** `POST /v1/downloads` con datos válidos DEBE responder `202` con un `job_id` y dejar el trabajo en estado `QUEUED`. ← SRS-001 AC-028
- **AC-002 (Procesamiento de datos):** El sistema DEBE rechazar con `422` e `INVALID_PARAMETERS`, sin abrir el navegador, una identificación que no sea numérica de 10 dígitos (cédula) o de 13 dígitos terminados en `001` (RUC), una fecha que no tenga el formato `AAAA-MM-DD` o que no exista en el calendario, un `date_from` posterior a `date_to`, un `date_from` posterior a hoy, un rango de más de 12 meses o un código de tipo de comprobante desconocido. ← SRS-001 AC-001
- **AC-003 (Reglas de negocio):** El sistema DEBE rechazar siempre con `422` e `INVALID_PARAMETERS` una identificación cuyo dígito verificador sea inválido (cédula módulo 10; RUC según persona natural, sociedad privada o sociedad pública), sin opción de continuar. ← SRS-001 AC-001
- **AC-004 (Procesamiento de datos):** El sistema DEBE exigir al menos un tipo de comprobante en `voucher_types`; si falta, está vacío o repite un tipo, DEBE rechazar la petición con `422` e `INVALID_PARAMETERS`, y NO DEBE descargar todos los tipos por defecto. ← SRS-001 AC-001
- **AC-005 (Reglas de negocio):** Si ya hay un trabajo en curso, `POST /v1/downloads` DEBE responder `409` con `JOB_IN_PROGRESS`, NO DEBE crear otro trabajo y DEBE incluir en el campo `error.details` el avance del trabajo en curso (identificador, estado, paso, mes y día en proceso, descargados, total, faltantes por procesar, porcentaje, tiempo transcurrido, tiempo estimado restante e identificación con el RUC parcialmente oculto). ← SRS-001 AC-028
- **AC-006 (Casos de uso):** `GET /v1/downloads/{job_id}` DEBE informar el estado del trabajo, el paso en curso, el mes y el día en proceso, el progreso (descargados, total, faltantes por procesar y porcentaje), la hora de inicio, el tiempo transcurrido y el tiempo estimado restante, y el rango efectivo de fechas. ← SRS-001 AC-012
- **AC-007 (Casos de uso):** `GET /v1/downloads/{job_id}` sobre un `job_id` inexistente DEBE responder `404` con `JOB_NOT_FOUND`. ← SRS-001 AC-030
- **AC-008 (Flujos de proceso):** El trabajo DEBE recorrer los estados `QUEUED`, `RUNNING`, `AWAITING_CAPTCHA`, `COMPLETED`, `FAILED` y `CANCELLED` según la sección 1.3 del SRS, sin salir de un estado final (`COMPLETED`, `FAILED`, `CANCELLED`). ← SRS-001 AC-028
- **AC-009 (Salidas del sistema):** Al terminar, el trabajo DEBE informar el resultado según la sección 1.3: `COMPLETED` con `outcome` `COMPLETED` o `COMPLETED_WITH_MISSING` y un resumen con los totales por estado de clave, los faltantes y las rutas de salida. ← SRS-001 AC-012, AC-026
- **AC-010 (Salidas del sistema):** Un trabajo `FAILED` DEBE informar en su campo `error` el `code` (`SRI_CREDENTIALS_REJECTED`, `SRI_UNAVAILABLE`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR` o `INTERNAL_ERROR`) y un `message` en español. ← SRS-001 AC-030
- **AC-011 (Seguridad):** La clave del SRI DEBE existir solo en memoria durante el trabajo y NO DEBE aparecer en respuestas, logs, bitácora ni disco. ← SRS-001 AC-018
- **AC-013 (Procesamiento de datos):** La carpeta de destino de los archivos descargados y la de los logs del bot NO DEBEN pedirse en la API: DEBEN configurarse al arrancar el servidor (variable de entorno o argumento); si no existen se intentan crear y, si no se puede crear o escribir en alguna, el servidor DEBE terminar al arrancar con un mensaje en español. ← SRS-001 AC-001
- **AC-014 (Procesamiento de datos):** Si el `date_to` cae en el mes actual y es posterior a hoy, el sistema DEBE recortarlo al día actual, no descargar fechas posteriores y devolver el rango efectivo en la respuesta; un mes futuro DEBE rechazarse con `422`. ← SRS-001 AC-001
- **AC-015 (Salidas del sistema):** Los archivos descargados DEBEN ubicarse en `<destino>\<identificación>\<AAAA-MM>\` según el mes de emisión y los logs del bot según el [ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md), con ambas carpetas raíz configurables al arrancar y no pedidas en la API. ← SRS-001 AC-006
- **AC-016 (Procesamiento de datos):** `POST /v1/downloads` DEBE aceptar el parámetro opcional `download_mode` con los valores `PENDING` (por defecto), `FAILED_ONLY` y `ALL`, DEBE rechazar con `422` e `INVALID_PARAMETERS` cualquier otro valor, e informar el modo usado en el trabajo. ← SRS-001 AC-034
- **AC-017 (Reglas de negocio):** El puerto de ejecución DEBE recibir el modo de descarga con la semántica de la sección 1.3 del SRS: `PENDING` consulta las claves sin estado o `FALTANTE`; `FAILED_ONLY`, las `FALTANTE` y `NO_AUTORIZADO`; `ALL`, todas las claves válidas sin importar su estado previo, sin duplicar comprobantes; las claves `INVÁLIDA` no se consultan en ningún modo. ← SRS-001 AC-034
- **AC-012 (Mantenibilidad):** La ejecución del trabajo DEBE delegarse en un puerto de ejecución, de modo que conectar la descarga real o agregar otra no requiera modificar los endpoints ni el ciclo de vida del trabajo. ← ADR-007

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **Documentación técnica:** [API-001: crear trabajo](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#post-downloads) · [API-001: consultar trabajo](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#get-downloads-job-id) · [MD-001: Solicitud de descarga](../../../../architecture/api-descargas/models/MD-001-solicitud-descarga.md) · [MD-002: Trabajo de descarga](../../../../architecture/api-descargas/models/MD-002-trabajo-descarga.md) · [MD-003: Progreso](../../../../architecture/api-descargas/models/MD-003-progreso-trabajo.md) · [MD-004: Resumen](../../../../architecture/api-descargas/models/MD-004-resumen-trabajo.md) · [MD-005: Clave no descargada](../../../../architecture/api-descargas/models/MD-005-clave-no-descargada.md) · [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md) · [DG-001: Estados del trabajo](../../../../architecture/api-descargas/diagrams/DG-001-estados-trabajo.md)
- **Decisiones y estándares:** [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) · [estándares de API](../../../../standards/api.md)
- **Historia previa:** [US-001: Servidor de API local con token Bearer y errores uniformes](../US-001-api-local-token-errores/README.md)

## Observaciones

- Los nombres de los campos, los valores de `progress.step`, los estados y motivos de clave en inglés y el formato `job_id` (UUID v4) están propuestos en el contrato técnico y se confirman al planificar.
- Contrato técnico actualizado ([índice](../../../../architecture/api-descargas/README.md)): propone contar los 12 meses como meses calendario inclusive, los nombres de las variables de entorno y argumentos de arranque, la estimación de tiempo (desde 5 claves procesadas) y el orden del recorrido; se confirman al planificar y no bloquean la historia.
- Decidido el 2026-11-16: el modo `ALL` permite la carga inicial de un usuario nuevo (repoblar todo el período aunque ya haya estados guardados); el límite de 12 meses por trabajo se mantiene y la aplicación consumidora encadena trabajos, uno a la vez. La implementación de cada modo llega con las historias de descarga real; aquí se valida el parámetro y se entrega al puerto de ejecución.
- Decidido el 2026-11-16: el período se recibe como fechas `date_from` y `date_to` (`AAAA-MM-DD`); un mes completo, varios meses o algunos días de un mes se expresan con el mismo par de fechas. Se mantiene el máximo de 12 meses. El tipo de comprobante es obligatorio (sin valor por defecto) y la carpeta de destino y la de logs no van en la petición.
- Decidido: las rutas de salida del resumen son absolutas y contienen la identificación completa; el ocultamiento del RUC aplica a logs y bitácora, no a la respuesta al llamador local (se aclara en el estándar de API).
- El estado de los trabajos en memoria (se pierde al reiniciar el servidor) es un supuesto del SRS-001 pendiente de confirmar.
