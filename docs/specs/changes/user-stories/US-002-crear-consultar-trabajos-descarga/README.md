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
  Casos de prueba: [TC-001](./test-cases/TC-001-post-valido-responde-202-queued-happy.md) · [TC-002](./test-cases/TC-002-post-un-solo-dia-aceptado-limite.md)
- **AC-002 (Procesamiento de datos):** El sistema DEBE rechazar con `422` e `INVALID_PARAMETERS`, sin abrir el navegador, una identificación que no sea numérica de 10 dígitos (cédula) o de 13 dígitos terminados en `001` (RUC), una fecha que no tenga el formato `AAAA-MM-DD` o que no exista en el calendario, un `date_from` posterior a `date_to`, un `date_from` posterior a hoy, un rango de más de 12 meses o un código de tipo de comprobante desconocido. ← SRS-001 AC-001
  Casos de prueba: [TC-003](./test-cases/TC-003-identificacion-no-numerica-o-longitud-invalida-error.md) · [TC-004](./test-cases/TC-004-ruc-sin-terminacion-001-error.md) · [TC-005](./test-cases/TC-005-fecha-formato-invalido-o-inexistente-error.md) · [TC-006](./test-cases/TC-006-date-from-posterior-a-date-to-error.md) · [TC-007](./test-cases/TC-007-date-from-posterior-a-hoy-error.md) · [TC-008](./test-cases/TC-008-rango-mayor-a-12-meses-error.md) · [TC-009](./test-cases/TC-009-tipo-de-comprobante-desconocido-error.md) · [TC-010](./test-cases/TC-010-rango-de-12-meses-exactos-aceptado-limite.md) · [TC-011](./test-cases/TC-011-rechazo-no-invoca-el-puerto-de-ejecucion-error.md)
- **AC-003 (Reglas de negocio):** El sistema DEBE rechazar siempre con `422` e `INVALID_PARAMETERS` una identificación cuyo dígito verificador sea inválido (cédula módulo 10; RUC según persona natural, sociedad privada o sociedad pública), sin opción de continuar. ← SRS-001 AC-001
  Casos de prueba: [TC-012](./test-cases/TC-012-cedula-y-ruc-persona-natural-validos-happy.md) · [TC-013](./test-cases/TC-013-cedula-o-ruc-natural-digito-verificador-invalido-error.md) · [TC-014](./test-cases/TC-014-ruc-sociedad-privada-valido-happy.md) · [TC-015](./test-cases/TC-015-ruc-sociedad-publica-valido-happy.md) · [TC-016](./test-cases/TC-016-ruc-sociedad-privada-o-publica-digito-invalido-error.md) · [TC-017](./test-cases/TC-017-tercer-digito-7-u-8-no-corresponde-a-ningun-tipo-limite.md)
- **AC-004 (Procesamiento de datos):** El sistema DEBE exigir al menos un tipo de comprobante en `voucher_types`; si falta, está vacío o repite un tipo, DEBE rechazar la petición con `422` e `INVALID_PARAMETERS`, y NO DEBE descargar todos los tipos por defecto. ← SRS-001 AC-001
  Casos de prueba: [TC-018](./test-cases/TC-018-voucher-types-uno-o-varios-validos-happy.md) · [TC-019](./test-cases/TC-019-voucher-types-ausente-o-vacio-error.md) · [TC-020](./test-cases/TC-020-voucher-types-con-tipo-repetido-error.md) · [TC-021](./test-cases/TC-021-voucher-types-los-seis-codigos-del-catalogo-limite.md)
- **AC-005 (Reglas de negocio):** Si ya hay un trabajo en curso, `POST /v1/downloads` DEBE responder `409` con `JOB_IN_PROGRESS`, NO DEBE crear otro trabajo y DEBE incluir en el campo `error.details` el avance del trabajo en curso (identificador, estado, paso, mes y día en proceso, descargados, total, faltantes por procesar, porcentaje, tiempo transcurrido, tiempo estimado restante e identificación con el RUC parcialmente oculto). ← SRS-001 AC-028
  Casos de prueba: [TC-022](./test-cases/TC-022-post-con-trabajo-en-curso-responde-409-error.md) · [TC-023](./test-cases/TC-023-409-incluye-avance-con-ruc-parcialmente-oculto-error.md) · [TC-024](./test-cases/TC-024-trabajo-queued-cuenta-como-en-curso-limite.md) · [TC-025](./test-cases/TC-025-trabajo-terminado-libera-el-turno-limite.md)
- **AC-006 (Casos de uso):** `GET /v1/downloads/{job_id}` DEBE informar el estado del trabajo, el paso en curso, el mes y el día en proceso, el progreso (descargados, total, faltantes por procesar y porcentaje), la hora de inicio, el tiempo transcurrido y el tiempo estimado restante, y el rango efectivo de fechas. ← SRS-001 AC-012
  Casos de prueba: [TC-026](./test-cases/TC-026-get-informa-estado-progreso-y-tiempos-happy.md) · [TC-027](./test-cases/TC-027-get-queued-sin-hora-de-inicio-limite.md) · [TC-028](./test-cases/TC-028-get-estimacion-nula-hasta-cinco-claves-procesadas-limite.md)
- **AC-007 (Casos de uso):** `GET /v1/downloads/{job_id}` sobre un `job_id` inexistente DEBE responder `404` con `JOB_NOT_FOUND`. ← SRS-001 AC-030
  Casos de prueba: [TC-029](./test-cases/TC-029-get-job-inexistente-responde-404-error.md) · [TC-030](./test-cases/TC-030-get-job-id-con-formato-no-uuid-responde-404-limite.md)
- **AC-008 (Flujos de proceso):** El trabajo DEBE recorrer los estados `QUEUED`, `RUNNING`, `AWAITING_CAPTCHA`, `COMPLETED`, `FAILED` y `CANCELLED` según la sección 1.3 del SRS, sin salir de un estado final (`COMPLETED`, `FAILED`, `CANCELLED`). ← SRS-001 AC-028
  Casos de prueba: [TC-031](./test-cases/TC-031-ciclo-queued-running-completed-happy.md) · [TC-032](./test-cases/TC-032-ciclo-con-captcha-vuelve-a-running-happy.md) · [TC-033](./test-cases/TC-033-ciclo-running-a-failed-error.md) · [TC-034](./test-cases/TC-034-estado-final-no-admite-transiciones-error.md)
- **AC-009 (Salidas del sistema):** Al terminar, el trabajo DEBE informar el resultado según la sección 1.3: `COMPLETED` con `outcome` `COMPLETED` o `COMPLETED_WITH_MISSING` y un resumen con los totales por estado de clave, los faltantes y las rutas de salida. ← SRS-001 AC-012, AC-026
  Casos de prueba: [TC-035](./test-cases/TC-035-completed-con-resumen-de-claves-y-rutas-happy.md) · [TC-036](./test-cases/TC-036-completed-with-missing-lista-los-faltantes-happy.md) · [TC-037](./test-cases/TC-037-resumen-sin-claves-totales-en-cero-limite.md) · [TC-038](./test-cases/TC-038-outcome-nulo-fuera-de-completed-limite.md)
- **AC-010 (Salidas del sistema):** Un trabajo `FAILED` DEBE informar en su campo `error` el `code` (`SRI_CREDENTIALS_REJECTED`, `SRI_UNAVAILABLE`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR` o `INTERNAL_ERROR`) y un `message` en español. ← SRS-001 AC-030
  Casos de prueba: [TC-039](./test-cases/TC-039-failed-informa-codigo-y-mensaje-en-espanol-error.md) · [TC-040](./test-cases/TC-040-failed-error-nulo-fuera-de-failed-limite.md)
- **AC-011 (Seguridad):** La clave del SRI DEBE existir solo en memoria durante el trabajo y NO DEBE aparecer en respuestas, logs, bitácora ni disco. ← SRS-001 AC-018
  Casos de prueba: [TC-041](./test-cases/TC-041-clave-no-aparece-en-ninguna-respuesta-happy.md) · [TC-042](./test-cases/TC-042-clave-no-aparece-en-logs-ni-en-disco-happy.md) · [TC-043](./test-cases/TC-043-clave-se-descarta-al-llegar-a-estado-final-limite.md)
- **AC-013 (Procesamiento de datos):** La carpeta de destino de los archivos descargados y la de los logs del bot NO DEBEN pedirse en la API: DEBEN configurarse al arrancar el servidor (variable de entorno o argumento); si no existen se intentan crear y, si no se puede crear o escribir en alguna, el servidor DEBE terminar al arrancar con un mensaje en español. ← SRS-001 AC-001
  Casos de prueba: [TC-046](./test-cases/TC-046-carpetas-se-leen-del-entorno-o-argumento-happy.md) · [TC-047](./test-cases/TC-047-carpeta-inexistente-se-crea-al-arrancar-limite.md) · [TC-048](./test-cases/TC-048-carpeta-no-creable-o-no-escribible-impide-arrancar-error.md) · [TC-049](./test-cases/TC-049-campos-de-carpeta-en-la-peticion-se-rechazan-error.md)
- **AC-014 (Procesamiento de datos):** Si el `date_to` cae en el mes actual y es posterior a hoy, el sistema DEBE recortarlo al día actual, no descargar fechas posteriores y devolver el rango efectivo en la respuesta; un mes futuro DEBE rechazarse con `422`. ← SRS-001 AC-001
  Casos de prueba: [TC-050](./test-cases/TC-050-date-to-en-mes-actual-se-recorta-a-hoy-happy.md) · [TC-051](./test-cases/TC-051-date-to-igual-a-hoy-no-se-recorta-limite.md) · [TC-052](./test-cases/TC-052-date-to-en-mes-futuro-se-rechaza-error.md) · [TC-053](./test-cases/TC-053-rango-efectivo-no-cambia-tras-medianoche-limite.md)
- **AC-015 (Salidas del sistema):** Los archivos descargados DEBEN ubicarse en `<destino>\<identificación>\<AAAA-MM>\` según el mes de emisión y los logs del bot según el [ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md), con ambas carpetas raíz configurables al arrancar y no pedidas en la API. ← SRS-001 AC-006
  Casos de prueba: [TC-054](./test-cases/TC-054-archivos-se-ubican-por-identificacion-y-mes-de-emision-happy.md) · [TC-055](./test-cases/TC-055-comprobante-de-fin-de-mes-va-a-su-propio-mes-limite.md) · [TC-056](./test-cases/TC-056-logs-del-bot-van-en-la-carpeta-de-logs-configurada-happy.md)
- **AC-016 (Procesamiento de datos):** `POST /v1/downloads` DEBE aceptar el parámetro opcional `download_mode` con los valores `PENDING` (por defecto), `FAILED_ONLY` y `ALL`, DEBE rechazar con `422` e `INVALID_PARAMETERS` cualquier otro valor, e informar el modo usado en el trabajo. ← SRS-001 AC-034
  Casos de prueba: [TC-057](./test-cases/TC-057-download-mode-ausente-se-informa-como-pending-happy.md) · [TC-058](./test-cases/TC-058-download-mode-valores-validos-se-informan-happy.md) · [TC-059](./test-cases/TC-059-download-mode-no-reconocido-error.md) · [TC-060](./test-cases/TC-060-download-mode-distingue-mayusculas-limite.md) · [TC-061](./test-cases/TC-061-download-mode-nulo-equivale-a-pending-limite.md)
- **AC-017 (Reglas de negocio):** El puerto de ejecución DEBE recibir el modo de descarga con la semántica de la sección 1.3 del SRS: `PENDING` consulta las claves sin estado o `FALTANTE`; `FAILED_ONLY`, las `FALTANTE` y `NO_AUTORIZADO`; `ALL`, todas las claves válidas sin importar su estado previo, sin duplicar comprobantes; las claves `INVÁLIDA` no se consultan en ningún modo. ← SRS-001 AC-034
  Casos de prueba: [TC-062](./test-cases/TC-062-el-puerto-recibe-el-modo-solicitado-happy.md) · [TC-063](./test-cases/TC-063-modo-omitido-llega-al-puerto-como-pending-limite.md)
- **AC-012 (Mantenibilidad):** La ejecución del trabajo DEBE delegarse en un puerto de ejecución, de modo que conectar la descarga real o agregar otra no requiera modificar los endpoints ni el ciclo de vida del trabajo. ← ADR-007
  Casos de prueba: [TC-044](./test-cases/TC-044-cambiar-el-ejecutor-no-modifica-endpoints-ni-ciclo-happy.md) · [TC-045](./test-cases/TC-045-la-interfaz-no-depende-de-ejecutores-concretos-happy.md)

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
