---
id: SRS-001
type: srs
status: Draft
created: 2026-11-13
updated: 2026-11-16
---

# SRS-001: Descarga de comprobantes electrónicos recibidos del SRI

## 1. Introducción

### 1.1 Propósito

Hoy un contador descarga a mano, uno por uno, los comprobantes electrónicos recibidos de cada cliente
desde el portal SRI en Línea, lo que toma horas por cliente y por mes y es propenso a omisiones. Este
requerimiento define un motor local, expuesto como **API HTTP local** para que una aplicación aparte (o
Postman) lo invoque, que con la identificación (RUC o cédula), la clave y un rango de meses, descarga todos los comprobantes recibidos del período, los organiza y entrega XML, PDF (RIDE) y un
Excel por mes, más un reporte que garantiza que no falte ninguno.

### 1.2 Alcance del producto

Motor de descargas `sri_descargas` que se ejecuta en el PC del contador (Windows) como ejecutable que
arranca un servidor HTTP local ([ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md)). Cubre: API
HTTP con token Bearer y trabajos asíncronos, recepción de los datos de cada trabajo, inicio de sesión en SRI en Línea, obtención del listado de
claves de acceso, descarga de XML autorizados, almacenamiento local, generación de RIDE y Excel,
conciliación, reintento, reanudación y bitácora.

**Fuera de alcance:**

- Interfaz gráfica (ventana de escritorio): se aborda en un requerimiento posterior.
- Validación real del token (emisión, expiración, revocación, sesión y permisos): por ahora cualquier token no
  vacío es válido; los estados de error ya quedan definidos (FR-022, FR-023).
- Exposición de la API fuera del propio equipo (red local o internet).
- Licenciamiento y cobro (ver [arquitectura de la solución](../../../../propuestas/arquitectura-solucion.md)).
- Varios clientes en una misma ejecución.
- Comprobantes **emitidos** por el contribuyente.
- Guardar credenciales del SRI.
- Excel consolidado de un rango de varios meses.
- Integración con sistemas contables, clasificación de gastos personales y apoyo a declaraciones.

### 1.3 Definiciones, acrónimos y abreviaturas

- **Glosario:** [`docs/glossary.md`](../../../../glossary.md)
- **SRI:** Servicio de Rentas Internas del Ecuador.
- **LOPDP:** Ley Orgánica de Protección de Datos Personales del Ecuador.
- **Identificación:** RUC (13 dígitos) o cédula (10 dígitos) con la que el contador inicia sesión por el cliente.
- **`<destino>`:** carpeta raíz de salida; por defecto `Documentos\AppContable`. Se configura al arrancar el servidor (variable de entorno o argumento), no se pide en la API. La carpeta de logs (ADR-005) se configura igual.
- **Trabajo (`job`):** una descarga solicitada a la API para un cliente y un rango de meses; se identifica con
  un `job_id`.
- **Aplicación consumidora:** la aplicación aparte (o Postman) que invoca la API con un token Bearer.

#### Tipos de comprobante

| Código (clave de acceso) | Tipo | Hoja del Excel |
|---|---|---|
| 01 | Factura | Comprobantes |
| 03 | Liquidación de compra | Comprobantes |
| 04 | Nota de crédito | Comprobantes |
| 05 | Nota de débito | Comprobantes |
| 06 | Guía de remisión | Guías |
| 07 | Comprobante de retención | Retenciones |

#### Estados finales de una clave

| Estado | Significado | Dónde aparece |
|---|---|---|
| `DESCARGADO` | XML autorizado obtenido, guardado y registrado. Definitivo. | Hoja de su tipo, PDF, base local, Resumen |
| `NO_AUTORIZADO` | El SRI responde un estado distinto de `AUTORIZADO` (rechazado, anulado, no autorizado). Definitivo: no se vuelve a consultar. | Resumen y hoja No descargados (con el estado del SRI) |
| `FALTANTE` | No se obtuvo el XML; lleva un motivo y, si el SRI respondió, su mensaje. **Único estado que se reintenta.** | Resumen y hoja No descargados |
| `INVÁLIDA` | La clave del listado no tiene 49 dígitos o falla el dígito verificador. Definitivo. | Resumen y hoja No descargados del Excel del mes del listado del que vino (Tipo y Fecha de emisión con «-» si la clave no permite leerlos), y bitácora |

Motivos de `FALTANTE`: `NO_ENCONTRADO` (el web service no tiene el comprobante), `RED_AGOTADA` (se agotaron
los reintentos), `FUERA_DE_RANGO` (el SRI rechaza la consulta por la fecha de emisión del comprobante,
p. ej. mensaje 80 «fecha de emisión fuera del rango permitido»; típico de comprobantes antiguos), `XML_INVALIDO` (la
respuesta o el comprobante no son XML válido).

#### Resultado final de una ejecución

| Resultado | Cuándo | Estado del trabajo en la API |
|---|---|---|
| `COMPLETADO` | Todas las claves válidas en `DESCARGADO` o `NO_AUTORIZADO` | `COMPLETED` con `outcome` = `COMPLETED` |
| `COMPLETADO_CON_FALTANTES` | Terminó, pero quedan claves en `FALTANTE` | `COMPLETED` con `outcome` = `COMPLETED_WITH_MISSING` |
| `FALLIDO` | Error irrecuperable (inicio de sesión rechazado, captcha sin resolver, disco lleno, portal no disponible tras los reintentos) | `FAILED` con `error.code` |
| `INTERRUMPIDO` | La aplicación canceló el trabajo (`DELETE`) o se detuvo el servidor | `CANCELLED` |

Estados de un trabajo: `QUEUED` (aceptado, en espera), `RUNNING`, `AWAITING_CAPTCHA` (esperando que una
persona resuelva el captcha en Edge), `COMPLETED`, `FAILED` y `CANCELLED`.

#### Modos de descarga

| Modo | Claves que consulta el trabajo |
|---|---|
| `PENDING` (por defecto) | Las claves válidas sin estado o en `FALTANTE`. Es el comportamiento de FR-005 y FR-011. |
| `FAILED_ONLY` | Solo las claves que ya tienen estado `FALTANTE` o `NO_AUTORIZADO`, para corregirlas; no consulta las nuevas ni las `DESCARGADO`. |
| `ALL` | Todas las claves válidas del listado, sin importar su estado previo (`DESCARGADO`, `NO_AUTORIZADO`, `FALTANTE` o sin estado): vuelve a consultarlas, vuelve a guardar el XML y el PDF y regenera la base local y el Excel del mes, sin duplicar comprobantes (BR-02). Pensado para la carga inicial de un usuario nuevo o para repoblar datos. |

Las claves `INVÁLIDA` no se consultan en ningún modo (no tienen forma de clave válida).

### 1.4 Objetivos y métricas de éxito

| ID | Objetivo de negocio | Métrica | Valor objetivo | Plazo |
| -- | ------------------- | ------- | -------------- | ----- |
| OB-01 | Que el contador no pierda ningún comprobante recibido de sus clientes | % de claves válidas del listado del SRI en estado final `DESCARGADO`, `NO_AUTORIZADO` o `FALTANTE` con motivo | 100 % | v1 |
| OB-02 | Reducir drásticamente el tiempo de descarga frente al proceso manual | Tiempo de descarga de un mes típico (~200 comprobantes), sin contar login ni captcha | < 5 minutos | v1 |

### 1.5 Referencias

- Ficha técnica de comprobantes electrónicos — esquema off-line del SRI: estructura de la clave de acceso, XML de cada tipo y contenido obligatorio del RIDE. La versión exacta usada se registra en el ADR del RIDE al implementar FR-008.
- Web service `AutorizacionComprobantesOffline` del SRI: `https://cel.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline?wsdl`.
- Ley Orgánica de Protección de Datos Personales (Ecuador, 2021).

## 2. Descripción general del producto

### 2.1 Perspectiva del producto

Es el primer componente del producto App-Contable: el motor que obtiene la información del SRI. Funciona de
forma independiente (API HTTP local) y deja los datos en una base local que consumirá la futura aplicación de
escritorio con licencias, que lo invocará mediante la API. Convive con dos sistemas externos del SRI: el portal SRI en Línea (con
credenciales y captcha) y el web service público de autorización (sin credenciales). La estrategia está
decidida en [ADR-001](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md).

### 2.2 Funciones del producto

- Exponer una API HTTP local con token Bearer; recibir por trabajo los datos de un cliente (identificación,
  clave, rango de meses, tipos, destino) y ejecutarlo en forma asíncrona, consultable por `job_id`.
- Cancelar un trabajo en curso y reintentar solo las claves `FALTANTE` de un trabajo terminado.
- Iniciar sesión en el portal y obtener el listado de claves de acceso por mes y tipo.
- Descargar el XML autorizado de cada clave que aún no esté descargada.
- Guardar y leer los comprobantes; generar PDF (RIDE) y un Excel por mes.
- Conciliar el listado con lo descargado, reportar faltantes, reintentar y reanudar.
- Registrar cada paso en una bitácora mensual con capturas de pantalla en los errores.

### 2.3 Restricciones del producto

- Ejecución 100 % local en el PC del contador; las credenciales nunca salen del equipo (ver sección 10). El
  servidor HTTP atiende solo los hosts y orígenes de la lista blanca, por defecto el propio equipo (NFR-007).
- Los identificadores del código van en inglés y los resúmenes de archivo, docstrings, logs y mensajes en
  español ([estándar de estilo de código](../../../../standards/coding-style.md)); los campos y códigos de
  la API van en inglés.
- Solo herramientas gratuitas y de código abierto.
- Depende de la disponibilidad y del formato del portal y del web service del SRI, que no controlamos.
- Estrategia de obtención impuesta por [ADR-001](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md):
  portal para el listado y web service para los XML; el portal se automatiza con el **Microsoft Edge**
  instalado, en una ventana visible, con un **perfil persistente por RUC** en
  `%LOCALAPPDATA%\AppContable\perfiles\<identificación>`, con el guardado de contraseñas y el
  autocompletado de formularios desactivados.
- Las URLs y selectores del portal se definen en un único módulo del adaptador del portal
  ([`security/CR-004`](../../../../standards/security.md#criterios-de-cumplimiento)).
- La base local es única para todos los clientes: `%LOCALAPPDATA%\AppContable\datos\app_contable.db`
  (modelo detallado: `/design-define`, en documentación técnica bajo `docs/architecture/`).
- El código de producción no escribe en consola fuera de la capa de interfaces
  ([`observability/CR-007`](../../../../standards/observability.md#criterios-de-cumplimiento)).

### 2.4 Características de los usuarios y escenarios de uso

- **Aplicación consumidora:** invoca la API en nombre del contador (o un desarrollador desde Postman). Envía
  el token Bearer y los datos del cliente en cada trabajo y consulta su estado hasta que termina.
- **Contador:** es el usuario final (cliente del negocio App-Contable). Gestiona varios clientes; nivel
  técnico básico-medio; uso mensual por cliente (cierre mensual) y anual (gastos personales). Ingresa las
  credenciales del cliente en la aplicación consumidora en cada trabajo y resuelve el captcha en Edge.

| ID | Actor | Escenario | Resultado esperado | FR-XXX relacionados |
| -- | ----- | --------- | ------------------ | ------------------- |
| SC-01 | Contador (vía aplicación consumidora) | Al cierre del mes, elige a un cliente, ingresa su identificación, clave y el mes; la aplicación crea el trabajo y consulta su estado; si aparece un captcha (`AWAITING_CAPTCHA`), el contador lo resuelve en la ventana de Edge. | Tiene en `<destino>\<identificación>\<AAAA-MM>\` los XML, PDF y el Excel del mes, y el resumen indica 100 % conciliado. | FR-001 a FR-013, FR-021, FR-022 |
| SC-02 | Contador (vía aplicación consumidora) | Para la declaración anual de gastos personales, descarga enero a diciembre de un cliente. | Obtiene los 12 meses en un solo trabajo, con un Excel por mes y el resumen conciliado. | FR-001, FR-003, FR-009, FR-010 |
| SC-03 | Contador (vía aplicación consumidora) | La descarga se corta (se va la luz o internet, o la aplicación cancela el trabajo) y se crea un trabajo nuevo con los mismos datos. | El motor continúa: solo pide las claves no descargadas y no duplica nada. | FR-005, FR-011, FR-017, FR-024 |
| SC-04 | Contador (vía aplicación consumidora) | Días después repite el mismo mes para traer comprobantes que llegaron tarde, o reintenta las claves que quedaron faltantes de un trabajo. | Solo se descargan los nuevos y los faltantes, y el Excel del mes se regenera completo. | FR-005, FR-009, FR-010, FR-025 |

### 2.5 Supuestos y dependencias

| Capacidad | Supuesto | Origen |
| --------- | -------- | ------ |
| Autenticación | Se reutiliza — la del portal SRI en Línea para el cliente; la API recibe un token Bearer cuya emisión y validación real corresponde a la aplicación consumidora o a un servicio futuro (hoy basta cualquier token no vacío); el motor no tiene usuarios propios | SRI; [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md) |
| Auditoría / logging | Está en el alcance de este SRS | Se construye en este requerimiento (FR-013, [ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md)) |

- El PC del contador tiene Windows 10/11 de 64 bits con Microsoft Edge instalado y conexión a internet.
- El portal permite descargar el listado de comprobantes recibidos en `.txt` por mes de emisión y tipo
  (a confirmar contra el portal real en un laboratorio del portal).
- El web service de autorización entrega el XML autorizado con solo la clave de acceso (confirmado en
  [LAB-001](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md) para la llamada;
  para comprobantes antiguos se reporta el mensaje del SRI, FR-020).

### 2.6 Requisitos diferidos a futuras versiones

| Requisito | Motivo del diferimiento | Versión objetivo |
| --------- | ------------------------- | ------------------ |
| Interfaz gráfica de escritorio | Primero se valida el motor por API (Postman) | v2 |
| Validación real del token (expiración, revocación, sesión, permisos) | Hoy cualquier token no vacío es válido, detrás del puerto `TokenValidator` | Por definir |
| Varios clientes por ejecución | Decisión de negocio: uno a la vez | Por definir |
| Excel consolidado de un rango | Decisión de negocio: un Excel por mes | Por definir |
| Opción para borrar la sesión guardada de un cliente | Mitigación de R-05 | Por definir |

### 2.7 Fases de entrega

| Fase | Contenido (FR-XXX) | Criterio de salida | Fecha objetivo |
| ---- | ------------------ | ------------------ | -------------- |
| v1 | FR-001 a FR-026 | AC-001 a AC-034 cumplidos y ejecutable probado en un Windows limpio | Por definir |

## 3. Stack tecnológico

<!-- srs:stack-mode=decided -->
**Modo de resolución:** Definido por el usuario

| Capa | Tecnología | Justificación |
| ---- | ---------- | -------------- |
| Lenguaje y entorno | Python 3.12, pip + venv | [ADR-003](../../../../adr/ADR-003-stack-python-pip-venv.md) |
| Arquitectura | Hexagonal (puertos y adaptadores), paquete `sri_descargas` | [ADR-002](../../../../adr/ADR-002-arquitectura-hexagonal.md) |
| Automatización del portal | Playwright + Microsoft Edge del sistema | [ADR-001](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) |
| API HTTP local | FastAPI + uvicorn; host y puerto por entorno y lista blanca de hosts, orígenes CORS y dominios | [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md), [ADR-010](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md), [ADR-011](../../../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md) |
| Web service SOAP | httpx + lxml (cliente propio) | [ADR-004](../../../../adr/ADR-004-cliente-soap-propio-httpx-lxml.md) |
| Base de datos local | SQLite (biblioteca estándar) | [Arquitectura de la solución](../../../../propuestas/arquitectura-solucion.md) |
| Excel | openpyxl | Opción estándar gratuita (decisión del usuario); se registra como ADR al implementarla |
| PDF (RIDE) | ReportLab + python-barcode (código de barras de la clave) | Opción estándar gratuita (decisión del usuario); se registra como ADR al implementarla |
| Ejecutable | PyInstaller | Opción estándar gratuita (decisión del usuario); se registra como ADR al implementarla |
| Bitácora | Módulo propio, `.log` + `.jsonl` mensuales | [ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md) |

**Decisiones pendientes:** Ninguna.

## 4. Repositorios e implementación

| Repositorio | Tipo | Proyecto base | Notas |
| ----------- | ---- | -------------- | ----- |
| [App-Contable](https://github.com/spatriciopk-byte/App-Contable) | Existente (con cambios) | No aplica | Rama base `main`. Cambios en el paquete `src/sri_descargas/`. Seguir [AGENTS.md](../../../../../AGENTS.md) y los [estándares](../../../../standards/README.md). |

## 5. Requisitos funcionales

| ID | Categoría | Prioridad | Estado | Enunciado |
| -- | --------- | --------- | ------ | --------- |
| FR-001 | Interacción de usuario | Alta | Approved | El sistema DEBE recibir en cada petición `POST /v1/downloads` (los nombres definitivos de los campos se fijan en el contrato de `/design-define`): (a) identificación del cliente: DEBE rechazar con `INVALID_PARAMETERS` lo que no sea numérico de 10 dígitos (cédula) o 13 dígitos terminados en `001` (RUC) y lo que tenga un dígito verificador inválido (cédula módulo 10; RUC según sea de persona natural, sociedad privada o sociedad pública); (b) clave del SRI; (c) rango de fechas `date_from` y `date_to` en formato `AAAA-MM-DD` (p. ej. `2026-01-01` a `2026-10-31`): permite descargar un mes, varios meses o algunos días de un mes; DEBE rechazar un rango de más de 12 meses, un `date_from` posterior a `date_to` y un `date_from` posterior a hoy; si `date_to` cae en el mes actual y es posterior a hoy, DEBE recortarlo a hoy e informar el rango efectivo, y un mes futuro DEBE rechazarse; (d) tipos de comprobante como lista de códigos, con al menos uno obligatorio y sin valor por defecto; (e) modo de descarga `download_mode` (`PENDING`, `FAILED_ONLY` o `ALL`; por defecto `PENDING`, ver FR-026). Las carpetas `<destino>` y de logs NO se piden en la API: se configuran al arrancar el servidor. Si algún dato es inválido, DEBE responder `422` sin abrir el navegador. La clave NO DEBE guardarse. |
| FR-002 | Integraciones | Alta | Approved | El sistema DEBE iniciar sesión en SRI en Línea reutilizando la sesión guardada de esa identificación si sigue vigente (vigente = al abrir «Comprobantes electrónicos recibidos» no aparece el formulario de inicio de sesión). Si aparece un captcha, DEBE pasar el trabajo a `AWAITING_CAPTCHA` y esperar hasta 5 minutos a que el contador lo resuelva en la ventana de Edge; si no se resuelve, DEBE terminar el trabajo en `FAILED` con `error.code` = `CAPTCHA_TIMEOUT`. |
| FR-003 | Integraciones | Alta | Approved | Por cada mes de emisión y tipo seleccionados, el sistema DEBE recorrer el período mes a mes y día a día (sin pasar del día actual) y obtener del portal el listado de comprobantes recibidos (reporte `.txt`) y DEBE conservarlo tal como llegó en `<destino>\<identificación>\<AAAA-MM>\listados\`. Si el portal indica que no hay comprobantes, DEBE registrar el mes y tipo con 0 comprobantes y NO DEBE tratarlo como error. |
| FR-004 | Procesamiento de datos | Alta | Approved | El sistema DEBE extraer las claves de acceso del listado, marcar como `INVÁLIDA` las que no tengan 49 dígitos o fallen el dígito verificador módulo 11, y registrar cada clave válida una sola vez. |
| FR-005 | Integraciones | Alta | Approved | El sistema DEBE obtener del web service de autorización del SRI el XML autorizado de cada clave válida que corresponda según el modo de descarga (FR-026); en el modo `PENDING` (por defecto) son las que aún no tienen estado o están en `FALTANTE` para ese cliente y NO DEBE volver a consultar claves en `DESCARGADO`, `NO_AUTORIZADO` o `INVÁLIDA`. |
| FR-006 | Procesamiento de datos | Alta | Approved | El sistema DEBE guardar cada XML autorizado en `<destino>\<identificación>\<AAAA-MM>\xml\<clave>.xml`, donde `AAAA-MM` es el mes de emisión del comprobante. El archivo DEBE contener la autorización completa (estado, número de autorización, fecha de autorización, ambiente) con el comprobante dentro. |
| FR-007 | Procesamiento de datos | Alta | Approved | El sistema DEBE leer cada XML y almacenar en la base local los datos del comprobante (tipo, emisor, fechas, totales, estado), su detalle y sus impuestos, para que otras aplicaciones los consuman. |
| FR-008 | Salidas del sistema | Media | Approved | El sistema DEBE generar el PDF (RIDE) de cada comprobante `DESCARGADO` en `<destino>\<identificación>\<AAAA-MM>\pdf\<clave>.pdf`, con el contenido obligatorio que la ficha técnica del SRI define para su tipo (factura, nota de crédito, nota de débito y liquidación de compra; comprobante de retención; guía de remisión) y el código de barras de la clave de acceso. |
| FR-009 | Salidas del sistema | Alta | Approved | El sistema DEBE generar un Excel por mes en `<destino>\<identificación>\<AAAA-MM>\comprobantes_<identificación>_<AAAA-MM>.xlsx` con las hojas definidas en la sección 9.1 (Comprobantes, Detalle IVA, Retenciones, Guías, Resumen, No descargados). Al repetir un mes, DEBE regenerarlo con todos los comprobantes de ese mes guardados en la base local, de todos los tipos, aunque en esa ejecución se hayan elegido menos tipos. |
| FR-010 | Flujos de proceso | Alta | Approved | El sistema DEBE asignar a cada clave del listado un estado final (`DESCARGADO`, `NO_AUTORIZADO`, `FALTANTE` con motivo, o `INVÁLIDA`; ver 1.3), reportar los no descargados en la hoja No descargados y en el resumen del trabajo; el reintento de las claves en `FALTANTE` se solicita aparte (FR-025). |
| FR-011 | Flujos de proceso | Alta | Approved | El sistema DEBE reanudar por clave: en cualquier ejecución de un cliente, DEBE volver a consultar los listados de los meses pedidos y DEBE descargar, en el modo `PENDING`, solo las claves sin estado o en `FALTANTE`, sin duplicar comprobantes, aunque el rango o los tipos difieran de la ejecución anterior. |
| FR-012 | Interacción de usuario | Media | Approved | El sistema DEBE informar en `GET /v1/downloads/{job_id}` el estado del trabajo, el paso en curso, el mes y día en proceso, el progreso de la descarga (descargados, total, faltantes por procesar y porcentaje), la hora de inicio, el tiempo transcurrido, el tiempo estimado restante y, al terminar, un resumen con los totales por estado, los faltantes y las rutas de salida. |
| FR-013 | Flujos de proceso | Alta | Approved | El sistema DEBE registrar cada paso en la bitácora mensual, con captura de pantalla solo en los eventos de error, según [ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md) y el [estándar de observabilidad](../../../../standards/observability.md). |
| FR-014 | Reglas de negocio | Alta | Approved | El sistema DEBE marcar como `NO_AUTORIZADO`, con el estado devuelto por el SRI, las claves cuyo estado no sea `AUTORIZADO`, salvo cuando el SRI responda `RECHAZADA` con el mensaje de identificador `80` (rechazo por fecha de emisión), que DEBE marcarse `FALTANTE` con motivo `FUERA_DE_RANGO`; DEBE mostrarlas en el resumen y en la hoja No descargados, y NO DEBE incluirlas en las hojas de comprobantes ni generar su PDF. |
| FR-015 | Flujos de proceso | Media | Approved | Si el Excel del mes está abierto o bloqueado, el sistema DEBE guardarlo como `comprobantes_<identificación>_<AAAA-MM>_<HHMMSS>.xlsx` e informar la ruta usada en el resumen del trabajo. |
| FR-016 | Procesamiento de datos | Media | Approved | Si en `xml\` existe el XML de una clave que no está registrada como `DESCARGADO`, el sistema DEBE validarlo y registrarlo sin volver a descargarlo; si no es un XML autorizado válido, DEBE descargarlo de nuevo. |
| FR-017 | Flujos de proceso | Alta | Approved | Ante una cancelación (FR-024), la detención del servidor o un error irrecuperable (por ejemplo, disco lleno, `error.code` = `STORAGE_ERROR`), el sistema DEBE conservar el estado de cada clave ya procesada, cerrar el navegador y registrar el fin de la ejecución como `INTERRUMPIDO` o `FALLIDO`. |
| FR-018 | Reglas de negocio | Alta | Approved | Si el portal rechaza la identificación o la clave, el sistema DEBE terminar el trabajo en `FAILED` con `error.code` = `SRI_CREDENTIALS_REJECTED` y un mensaje en español, sin reintentar el inicio de sesión, para no provocar el bloqueo de la cuenta del cliente. |
| FR-019 | Salidas del sistema | Media | Approved | Al terminar, el sistema DEBE informar el resultado de la ejecución (`COMPLETADO`, `COMPLETADO_CON_FALTANTES`, `FALLIDO` o `INTERRUMPIDO`) como estado final del trabajo según la sección 1.3 y registrarlo en la bitácora. |
| FR-020 | Salidas del sistema | Alta | Approved | Para toda clave que no quede en `DESCARGADO`, el sistema DEBE conservar el mensaje que devolvió el SRI (identificador, mensaje e información adicional) y DEBE mostrarlo en la hoja No descargados y en el resumen del trabajo, para que el contador sepa por qué no se descargó. |
| FR-021 | Integraciones | Alta | Approved | El sistema DEBE exponer una API HTTP local (por defecto `127.0.0.1`, ver NFR-007) con `POST /v1/downloads` (crea el trabajo y responde `202` con su `job_id`), `GET /v1/downloads/{job_id}` (estado, progreso y resumen) y `GET /health` (versión y servicio vivo, sin token). DEBE ejecutar un solo trabajo a la vez y responder `409` con `JOB_IN_PROGRESS` si hay uno en curso (BR-01), incluyendo en `error.details` el avance de ese trabajo (estado, paso, mes y día, descargados, total, faltantes, porcentaje, tiempo transcurrido y estimado restante, identificación con el RUC parcialmente oculto). Los mensajes al usuario van en español. |
| FR-022 | Seguridad | Alta | Approved | El sistema DEBE exigir en todo endpoint, salvo `GET /health`, la cabecera `Authorization: Bearer <token>` y validarla mediante el puerto `TokenValidator`. En esta versión DEBE aceptar cualquier token no vacío; sin token DEBE responder `401` con `TOKEN_MISSING`. El token NO DEBE escribirse en logs, bitácora ni respuestas. |
| FR-023 | Salidas del sistema | Alta | Approved | El sistema DEBE responder todo error con el formato `{"error": {"code": "...", "message": "..."}}` (más un campo opcional `details` con información adicional), con mensaje en español, sin trazas internas y con un código del catálogo de la sección 8.1 (`TOKEN_MISSING`, `TOKEN_INVALID`, `TOKEN_EXPIRED`, `TOKEN_REVOKED`, `SESSION_INVALID`, `SESSION_EXPIRED`, `INSUFFICIENT_PERMISSIONS`, `INVALID_PARAMETERS`, `JOB_IN_PROGRESS`, `JOB_NOT_FOUND`, `JOB_ALREADY_FINISHED`, `JOB_NOT_RETRYABLE`, `ROUTE_NOT_FOUND`, `METHOD_NOT_ALLOWED`, `INTERNAL_ERROR`). Los errores de ejecución del trabajo (`SRI_CREDENTIALS_REJECTED`, `SRI_UNAVAILABLE`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR`, `INTERNAL_ERROR`) DEBEN informarse en el campo `error` del trabajo en estado `FAILED`. |
| FR-024 | Flujos de proceso | Alta | Approved | El sistema DEBE permitir cancelar un trabajo en curso con `DELETE /v1/downloads/{job_id}`: DEBE conservar el estado de las claves ya procesadas, cerrar el navegador y dejar el trabajo en `CANCELLED`; sobre un trabajo ya terminado DEBE responder `409` con `JOB_ALREADY_FINISHED`. |
| FR-025 | Flujos de proceso | Alta | Approved | El sistema DEBE permitir reintentar las claves `FALTANTE` de un trabajo terminado con `POST /v1/downloads/{job_id}/retry`: DEBE crear un trabajo nuevo (`202` con su `job_id`) que consulte solo esas claves en el web service, sin iniciar sesión en el portal ni requerir la clave del SRI; si el trabajo no tiene claves `FALTANTE` DEBE responder `409` con `JOB_NOT_RETRYABLE`. |
| FR-026 | Flujos de proceso | Alta | Approved | El sistema DEBE aceptar en `POST /v1/downloads` el parámetro `download_mode` con los valores `PENDING` (por defecto), `FAILED_ONLY` y `ALL`, DEBE rechazar con `422` e `INVALID_PARAMETERS` cualquier otro valor y DEBE consultar en cada modo las claves definidas en la sección 1.3 (modos de descarga). En el modo `ALL` DEBE volver a guardar los XML y PDF, regenerar la base local y el Excel del mes sin duplicar comprobantes (BR-02), y DEBE informar en el trabajo el modo usado. |

## 6. Requisitos no funcionales

| ID | Categoría | Prioridad | Estado | Enunciado |
| -- | --------- | --------- | ------ | --------- |
| NFR-001 | Eficiencia de rendimiento | Alta | Approved | La descarga de un mes de ~200 comprobantes DEBE completarse en menos de 5 minutos, sin contar el inicio de sesión ni el captcha, medida con una conexión de al menos 10 Mbps, sin errores del SRI, como promedio de 3 corridas. |
| NFR-002 | Idoneidad funcional | Alta | Approved | El 100 % de las claves válidas del listado DEBEN terminar en `DESCARGADO`, `NO_AUTORIZADO` o `FALTANTE` con motivo (claves válidas = descargados + no autorizados + faltantes). |
| NFR-003 | Fiabilidad | Alta | Approved | Cada consulta al web service DEBE tener un tiempo de espera máximo de 30 segundos. Ante tiempo de espera agotado, error de conexión o respuesta HTTP 3xx (redirección), 5xx o 429 del web service, el sistema DEBE reintentar cada clave hasta 6 veces con esperas de 1, 2, 4, 8, 16 y 32 segundos; agotados los reintentos, DEBE marcarla `FALTANTE` con motivo `RED_AGOTADA`. NO DEBE seguir redirecciones. NO DEBE reintentar otras respuestas. NO DEBE superar 5 consultas simultáneas al web service. En el portal DEBE reintentar cada paso hasta 2 veces antes de terminar con error. |
| NFR-004 | Seguridad | Alta | Approved | La clave del SRI DEBE existir solo en memoria durante la ejecución: NO DEBE escribirse en disco, bitácora, base local, Excel, mensajes de error, respuestas de la API ni en el perfil del navegador (gestor de contraseñas y autocompletado desactivados); el token Bearer NO DEBE escribirse en logs ni respuestas. |
| NFR-005 | Portabilidad | Alta | Approved | El sistema DEBE ejecutarse en Windows 10 y 11 de 64 bits con Microsoft Edge instalado, sin requerir Python ni otras instalaciones (ejecutable autocontenido que arranca la API local). |
| NFR-006 | Mantenibilidad | Media | Approved | Adaptar el sistema a un cambio de URLs o selectores del portal DEBE requerir modificar un solo archivo. |
| NFR-007 | Seguridad | Alta | Approved | El host y el puerto de escucha DEBEN leerse de `SRI_DESCARGAS_HOST` y `SRI_DESCARGAS_PORT` (entorno o `.env`; por defecto `127.0.0.1` y `8765`). El servidor DEBE atender solo las peticiones cuya cabecera `Host` figure en `[inbound] allowed_hosts` de `config/allowlist.toml` (por defecto `127.0.0.1` y `localhost`), DEBE responder con CORS solo a los orígenes de `[cors] allowed_origins` (lista vacía: ninguno; el valor `*` NO DEBE aceptarse) y NO DEBE conectarse a dominios que no figuren en `[outbound] allowed_domains`. Una lista inválida DEBE impedir el arranque. |

## 7. Reglas de negocio

- **BR-01:** El sistema DEBE procesar un solo cliente por trabajo y un solo trabajo a la vez, y NO DEBE guardar sus credenciales; la aplicación consumidora DEBE enviarlas en cada trabajo → relacionado con FR-001, FR-021, NFR-004.
- **BR-02:** Un comprobante se identifica por su clave de acceso: la misma clave NO DEBE descargarse ni registrarse dos veces para el mismo cliente → relacionado con FR-004, FR-005, FR-011, FR-016.
- **BR-03:** El período solicitado NO DEBE superar 12 meses ni incluir fechas posteriores a hoy; si incluye el mes en curso, la descarga NO DEBE pasar del día actual (el `date_to` se recorta a hoy) → relacionado con FR-001.
- **BR-04:** El período se interpreta por **mes de emisión** del comprobante. Cada clave DEBE contarse, archivarse y aparecer en el Excel del mes de emisión que indica la propia clave (dígitos 1–8), sin importar en qué listado mensual apareció; el mes del listado solo determina dónde se archiva el `.txt`. Una clave emitida en un mes fuera del rango pedido DEBE descargarse igualmente, guardarse en su mes de emisión (regenerando el Excel de ese mes) y contarse en el resumen de la ejecución como «fuera del rango pedido» → relacionado con FR-003, FR-006, FR-009, FR-010.
- **BR-05:** Las notas de crédito reducen los totales: en la hoja Comprobantes sus valores DEBEN mostrarse en negativo y DEBEN restar en los totales del Resumen → relacionado con FR-009.

## 8. Interfaces externas

### 8.1 Interfaces de usuario y de programación

- **API HTTP local** (`http://127.0.0.1:8765` por defecto; host y puerto configurables por entorno, NFR-007, [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md),
  [estándar de API](../../../../standards/api.md)): contrato OpenAPI en `/docs`, importable en Postman.
  Autenticación con `Authorization: Bearer <token>`.
- **Ventana de Edge:** permanece visible para que el contador vea el avance y resuelva el captcha.

| Endpoint | Función | Respuesta |
|---|---|---|
| `POST /v1/downloads` | Crea un trabajo (FR-001, FR-021) | `202` con `job_id` |
| `GET /v1/downloads/{job_id}` | Estado, progreso y resumen (FR-012) | `200` con `status`, `outcome`, `progress`, `summary`, `error` |
| `DELETE /v1/downloads/{job_id}` | Cancela el trabajo (FR-024) | `200`; `409` si ya terminó |
| `POST /v1/downloads/{job_id}/retry` | Reintenta las `FALTANTE` (FR-025) | `202` con un `job_id` nuevo |
| `GET /health` | Versión y servicio vivo, sin token | `200` |

Catálogo de errores (formato `{"error": {"code", "message"}}`, FR-023):

| HTTP | Códigos |
|---|---|
| 400 | `HOST_NOT_ALLOWED` (la cabecera `Host` no figura en la lista blanca, NFR-007) |
| 401 | `TOKEN_MISSING`, `TOKEN_INVALID`, `TOKEN_EXPIRED`, `TOKEN_REVOKED`, `SESSION_INVALID`, `SESSION_EXPIRED` (la sesión es la de la aplicación que emitió el token, no la del SRI) |
| 403 | `INSUFFICIENT_PERMISSIONS` |
| 404 | `JOB_NOT_FOUND`, `ROUTE_NOT_FOUND` |
| 405 | `METHOD_NOT_ALLOWED` |
| 409 | `JOB_IN_PROGRESS`, `JOB_ALREADY_FINISHED`, `JOB_NOT_RETRYABLE` |
| 422 | `INVALID_PARAMETERS` |
| 500 | `INTERNAL_ERROR` |
| En el trabajo (`FAILED`) | `SRI_CREDENTIALS_REJECTED`, `SRI_UNAVAILABLE`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR`, `INTERNAL_ERROR` |

En esta versión solo se produce `TOKEN_MISSING` por el token; los demás códigos del token quedan definidos y
se verifican con un `TokenValidator` simulado hasta que exista la validación real.

### 8.2 Interfaces de hardware

- No aplica.

### 8.3 Interfaces de software

- **Portal SRI en Línea** (`srienlinea.sri.gob.ec`): inicio de sesión con identificación y clave, consulta
  «Comprobantes electrónicos recibidos» por año, mes, día y tipo, y descarga del reporte `.txt`. Puede
  presentar captcha (reCAPTCHA).
- **Web service de autorización del SRI** (`AutorizacionComprobantesOffline`, método
  `autorizacionComprobante`): recibe una clave de acceso y devuelve el estado y el XML autorizado. Público,
  sin credenciales.
- **Microsoft Edge** instalado en el sistema: navegador que controla el bot.

### 8.4 Interfaces de comunicaciones

- **HTTPS** hacia los dominios del SRI (`*.sri.gob.ec`); SOAP 1.1 sobre HTTPS para el web service.
- **HTTP** local para la API (por defecto `127.0.0.1`, NFR-007). El sistema solo se comunica con los dominios de `[outbound] allowed_domains`.

## 9. Requisitos de datos

| Entidad de datos | Descripción | Retención / privacidad | Volumen estimado |
| ------------------ | ------------ | ------------------------ | ------------------- |
| Listado del SRI | Reporte `.txt` original por mes y tipo | Se conserva en `listados\` del mes; contiene RUC y razones sociales | 1 a 6 archivos por mes |
| Comprobante | Cabecera del XML autorizado (tipo, emisor, fechas, totales, estado) | Base local única; se conserva indefinidamente; datos de terceros (LOPDP) | ~50–1 000 por cliente y mes |
| Detalle e impuestos | Líneas e impuestos de cada comprobante | Igual que Comprobante | ~5–20 por comprobante |
| Estado por clave | Estado final, motivo e intentos de cada clave por cliente; permite conciliar y reanudar | Base local; se conserva para repetir meses sin duplicar | Igual que Comprobante |
| Archivos de salida | XML, PDF (RIDE) y Excel por cliente y mes | En `<destino>` del contador | 1 XML + 1 PDF por comprobante; 1 Excel por mes |
| Sesión del navegador | Perfil de Edge por identificación con las cookies del SRI | `%LOCALAPPDATA%\AppContable\perfiles\` (ver R-05); sin contraseñas | 1 por cliente |
| Bitácora | Eventos de ejecución y capturas de error | 12 meses ([ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md)); sin contraseña y con RUC parcialmente oculto | 1 carpeta por mes |
| Credenciales y token | Identificación y clave del SRI; token Bearer de la API | Solo en memoria durante la petición o el trabajo; nunca persistidos ni escritos en logs | — |
| Trabajo de descarga | `job_id`, estado, progreso, resumen y error | En memoria; se pierde al reiniciar el servidor (el estado por clave sí persiste y permite reanudar) | 1 activo a la vez |

### 9.1 Estructura de salida y formato del Excel

```
<destino>\<identificación>\<AAAA-MM>\
├── listados\                              (FR-003)
├── xml\<clave>.xml                        (FR-006)
├── pdf\<clave>.pdf                        (FR-008)
└── comprobantes_<identificación>_<AAAA-MM>.xlsx   (FR-009)
```

| Hoja | Contenido | Columnas |
|---|---|---|
| Comprobantes | Facturas, notas de crédito, notas de débito y liquidaciones de compra `DESCARGADO`, una fila por comprobante | Tipo · Fecha de emisión · Fecha de autorización · RUC emisor · Razón social emisor · Número (establecimiento-punto-secuencial) · Base 0 % · Base gravada (suma de todas las tarifas) · No objeto de IVA · Exento de IVA · Descuento · ICE · IVA (suma de todas las tarifas) · Propina · Total · Clave de acceso |
| Detalle IVA | Una fila por comprobante y tarifa del bloque de totales del XML, incluidas 0 %, no objeto y exento (notas de crédito en negativo) | Clave de acceso · Tipo · Número · Código de tarifa · Tarifa (0 %, 5 %, 15 %, No objeto, Exento…) · Base imponible · Valor IVA |
| Retenciones | Comprobantes de retención `DESCARGADO`, una fila por impuesto retenido | Fecha de emisión · RUC agente de retención · Razón social · Número · Impuesto (renta / IVA / ISD) · Código de retención · Base imponible · % retención · Valor retenido · Documento sustento · Clave de acceso |
| Guías | Guías de remisión `DESCARGADO`, una fila por destinatario | Fecha de emisión · RUC emisor · Razón social · Número · Fecha inicio y fin de transporte · Transportista · Destinatario · Motivo de traslado · Clave de acceso |
| Resumen | Conciliación del mes | Por tipo: claves en listado · Inválidas · Descargados · No autorizados · Faltantes · Fecha de la última consulta del tipo; fila de totales; totales de Base 0 %, Base gravada, IVA y Total de la hoja Comprobantes (las notas de crédito restan, BR-05) |
| No descargados | Claves que no llegaron a `DESCARGADO` | Clave de acceso · Tipo · Fecha de emisión · Estado (`NO_AUTORIZADO`, `FALTANTE`, `INVÁLIDA`) · Motivo o estado del SRI · Mensaje del SRI · Intentos |

Las notas de crédito se muestran con sus valores en negativo (BR-05). El Total de cada fila es el
`importeTotal` del XML (en negativo para notas de crédito); las filas de ese comprobante en Detalle IVA (mismo signo)
suman sus bases (0 %, gravada, no objeto y exento) y su IVA.

## 10. Cumplimiento normativo

| Normativa / estándar | Requisito relacionado | Cómo se cumple |
| ----------------------- | ------------------------ | ----------------- |
| LOPDP — seguridad y confidencialidad de datos personales | NFR-004, NFR-007, BR-01 | La clave y el token solo existen en memoria; las credenciales nunca salen del equipo; la API atiende solo los hosts y orígenes de la lista blanca (por defecto el propio equipo) y se conecta solo a sus dominios permitidos; nada se envía a servidores propios. |
| LOPDP — minimización de datos en registros | FR-013 | La bitácora no registra la contraseña y oculta parcialmente el RUC ([estándar de observabilidad](../../../../standards/observability.md)). |
| Ficha técnica de comprobantes electrónicos del SRI | FR-004, FR-008 | Validación módulo 11 de la clave de acceso; el RIDE incluye el contenido obligatorio de su tipo y el código de barras de la clave. |
| Términos de uso del portal del SRI | FR-002, FR-018 | El captcha lo resuelve una persona; no se usan servicios de resolución automática ([`security/CR-003`](../../../../standards/security.md#criterios-de-cumplimiento)); no se reintenta un inicio de sesión rechazado. |

## 11. Diseño de interfaz (wireframes)

<!-- srs:ui-required=false -->
**¿Requiere diseño de interfaz?** No — esta versión expone una API HTTP (sección 8.1) y no tiene pantallas; la ventana de escritorio se especificará en un requerimiento posterior.

## 12. Verificación y trazabilidad

| ID | AC | Origen | Depende de | Método de verificación | Criterio de aceptación / verificación |
| -- | -- | ------ | ----------- | -------------------------- | --------------------------- |
| FR-001 | AC-001 | [`raw-requirement.md`](references/raw-requirement.md), [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | Ninguna | Prueba | Una identificación no numérica, de longitud distinta de 10/13 o con dígito verificador inválido, fechas con formato inválido, un `date_from` posterior a `date_to` o a hoy, un rango de más de 12 meses, un mes futuro una petición sin tipos de comprobante o con un `download_mode` desconocido se rechazan con `422` e `INVALID_PARAMETERS` y un mensaje en español, antes de abrir el navegador; un `date_to` posterior a hoy dentro del mes actual se recorta al día actual y la respuesta informa el rango efectivo. |
| FR-002 | AC-002 | [`raw-requirement.md`](references/raw-requirement.md) | FR-001 | Demostración | Con sesión vigente no se muestra el formulario de login; ante un captcha el trabajo pasa a `AWAITING_CAPTCHA` hasta que se resuelve; si pasan 5 minutos sin resolverse, termina en `FAILED` con `CAPTCHA_TIMEOUT`, un evento de error y su captura. |
| FR-003 | AC-003 | [`raw-requirement.md`](references/raw-requirement.md) | FR-002 | Demostración | Existe un `.txt` original en `listados\` por cada mes y tipo con comprobantes; los meses y tipos sin comprobantes figuran con 0 en el Resumen y en la bitácora, sin evento de error. |
| FR-004 | AC-004 | [`raw-requirement.md`](references/raw-requirement.md) | FR-003 | Prueba | Con un listado que contiene claves inválidas y duplicadas, las inválidas quedan en estado `INVÁLIDA` y cada clave válida se registra una sola vez. |
| FR-005 | AC-005 | [`raw-requirement.md`](references/raw-requirement.md) | FR-004 | Prueba | Al repetir el mismo período en modo `PENDING`, se hacen 0 consultas al web service para claves en `DESCARGADO`. |
| FR-006 | AC-006 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-005 | Prueba | Cada XML queda en `<destino>\<identificación>\<AAAA-MM>\xml\<clave>.xml` según su mes de emisión. |
| FR-007 | AC-007 | [`raw-requirement.md`](references/raw-requirement.md) | FR-006 | Prueba | Para comprobantes de muestra de cada uno de los 6 tipos, los datos almacenados coinciden con el XML: emisor, fechas, bases, IVA y total (o valores retenidos en retenciones). |
| FR-008 | AC-008 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-007 | Inspección + Prueba | Existe un PDF por comprobante `DESCARGADO`; para cada tipo, una lista de chequeo del contenido obligatorio de la ficha técnica comparada con un RIDE real del mismo tipo recibido por correo (anonimizado) queda completa; el código de barras decodifica la clave de acceso. |
| FR-009 | AC-009 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-007, FR-010 | Prueba | El Excel del mes tiene las 6 hojas de la sección 9.1; las filas corresponden a todos los `DESCARGADO` del mes de emisión guardados en la base (aunque la ejecución haya elegido menos tipos); las notas de crédito aparecen en negativo y restan; los conteos del Resumen cuadran con las hojas de detalle y con No descargados; por cada comprobante, la suma de las bases de Detalle IVA es igual a Base 0 % + Base gravada + No objeto + Exento, y la suma de sus valores es igual a su IVA, con el mismo signo. |
| FR-010 | AC-010 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-004, FR-005 | Prueba | Cada clave termina con un estado final; los no descargados aparecen con su motivo o estado (1.3); el reintento solo ocurre al solicitarlo (FR-025) y consulta únicamente las claves `FALTANTE` (0 consultas para `NO_AUTORIZADO` o `INVÁLIDA`). |
| FR-011 | AC-011 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-005 | Prueba | Si se interrumpe a mitad de la descarga y se vuelve a ejecutar (con el mismo u otro rango que lo incluya), el resultado es el mismo que sin cortes y no hay duplicados. |
| FR-012 | AC-012 | [`raw-requirement.md`](references/raw-requirement.md) | Ninguna | Demostración | `GET /v1/downloads/{job_id}` muestra el paso en curso, el mes y día en proceso, descargados/total/faltantes/porcentaje, el tiempo transcurrido y el estimado restante y, al final, los totales por estado, los faltantes y las rutas. |
| FR-013 | AC-013 | [`raw-requirement.md`](references/raw-requirement.md) | Ninguna | Prueba | La bitácora cumple `observability/CR-001` a `CR-006` del [estándar de observabilidad](../../../../standards/observability.md). |
| FR-014 | AC-014 | [`raw-requirement.md`](references/raw-requirement.md) | FR-005 | Prueba | Una clave con estado distinto de `AUTORIZADO` queda en `NO_AUTORIZADO` con el estado del SRI, aparece en Resumen y No descargados, y no tiene fila en Comprobantes ni PDF. |
| NFR-001 | AC-015 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-005 | Análisis | Según los tiempos de la bitácora, el promedio de 3 corridas de un mes de ~200 comprobantes, con conexión ≥ 10 Mbps y sin errores del SRI, es menor a 5 minutos sin contar login ni captcha. |
| NFR-002 | AC-016 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-010 | Prueba | Descargados + no autorizados + faltantes = total de claves válidas del listado (100 %). |
| NFR-003 | AC-017 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md), [LAB-001](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md) | FR-005 | Prueba | Con fallos simulados (tiempo agotado, 3xx, 5xx, 429), cada clave se reintenta como máximo 6 veces con esperas de 1–32 s y termina `FALTANTE`/`RED_AGOTADA`; una redirección nunca se sigue; otras respuestas no se reintentan; nunca hay más de 5 consultas simultáneas. |
| NFR-004 | AC-018 | [`raw-requirement.md`](references/raw-requirement.md) | FR-001 | Prueba | Tras una ejecución con una clave de prueba conocida y un token de prueba, buscarlos en `<destino>`, la bitácora, la base local, el perfil del navegador y las respuestas de la API da 0 apariciones. |
| NFR-005 | AC-019 | [`raw-requirement.md`](references/raw-requirement.md) | Ninguna | Demostración | El ejecutable completa una descarga en un Windows 10 y en un Windows 11 sin Python instalado. |
| NFR-006 | AC-020 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | Ninguna | Inspección | `security/CR-004` termina en `PASS` en `scripts\arch\verify.py` (todas las URLs y selectores del portal en un único archivo). |
| FR-015 | AC-021 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-009 | Prueba | Con el Excel del mes abierto (bloqueado), se crea `comprobantes_<identificación>_<AAAA-MM>_<HHMMSS>.xlsx` y el resumen del trabajo informa su ruta. |
| FR-016 | AC-022 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-005, FR-006 | Prueba | Con XML válidos ya presentes en `xml\` y no registrados, se registran sin consultar el web service; un XML corrupto se vuelve a descargar. |
| FR-017 | AC-023 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-011 | Prueba | Ante una cancelación por `DELETE` o un error de escritura simulado, las claves ya descargadas quedan en `DESCARGADO`, el navegador se cierra, el trabajo termina en `CANCELLED` o `FAILED` (`STORAGE_ERROR`) y la bitácora registra el fin `INTERRUMPIDO` o `FALLIDO`. |
| FR-018 | AC-024 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-002 | Demostración | Con una clave incorrecta, el sistema hace un solo intento de inicio de sesión y el trabajo termina en `FAILED` con `SRI_CREDENTIALS_REJECTED` y un mensaje en español. |
| FR-013 | AC-025 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | Ninguna | Inspección | `observability/CR-007` termina en `PASS` en `scripts\arch\verify.py` (sin `print()` fuera de la capa de interfaces). |
| FR-019 | AC-026 | [`raw-requirement-03`](references/raw-requirement-03-segunda-validacion.md) | FR-010, FR-017 | Prueba | En escenarios simulados de cada resultado (todo descargado; con faltantes; inicio de sesión rechazado; cancelación por `DELETE`), la API y la bitácora muestran `COMPLETADO`, `COMPLETADO_CON_FALTANTES`, `FALLIDO` e `INTERRUMPIDO`, con los estados de trabajo `COMPLETED` (`outcome` `COMPLETED` / `COMPLETED_WITH_MISSING`), `FAILED` y `CANCELLED` de la sección 1.3. |
| FR-020 | AC-027 | [`raw-requirement-04`](references/raw-requirement-04-comprobantes-antiguos.md) | FR-010, FR-014 | Prueba | Con una respuesta grabada del SRI que rechaza la clave por fecha (mensaje 80), la clave queda `FALTANTE` con motivo `FUERA_DE_RANGO` y el texto del mensaje del SRI aparece en la hoja No descargados y en el resumen; lo mismo para una respuesta `NO_AUTORIZADO` con su mensaje. |
| FR-021 | AC-028 | Solicitud de actualización del usuario (2026-11-16), [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md) | FR-001 | Prueba | Con el servidor en marcha, `POST /v1/downloads` responde `202` con `job_id`; `GET /v1/downloads/{job_id}` informa `QUEUED`, `RUNNING`, `AWAITING_CAPTCHA`, `COMPLETED`, `FAILED` y `CANCELLED` según el caso; un segundo `POST` con un trabajo en curso responde `409` `JOB_IN_PROGRESS` con el avance del trabajo en curso en `error.details`; `GET /health` responde `200` sin token. |
| FR-022 | AC-029 | Solicitud de actualización del usuario (2026-11-16), [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md) | FR-021 | Prueba | Sin cabecera Bearer, los endpoints (salvo `/health`) responden `401` `TOKEN_MISSING`; con cualquier token no vacío se aceptan; con un `TokenValidator` simulado que devuelve expirado, revocado, de sesión inválida o sin permisos, responden `401` (`TOKEN_EXPIRED`, `TOKEN_REVOKED`, `SESSION_INVALID`, `SESSION_EXPIRED`) o `403` (`INSUFFICIENT_PERMISSIONS`). |
| FR-023 | AC-030 | Solicitud de actualización del usuario (2026-11-16), [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md) | FR-021 | Prueba | Cada código del catálogo de la sección 8.1 se provoca en una prueba y la respuesta tiene la forma `{"error": {"code", "message"}}` con mensaje en español y sin trazas; los errores de ejecución aparecen en el campo `error` de un trabajo `FAILED`. |
| NFR-007 | AC-031 | Solicitud de actualización del usuario (2026-11-16), [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md) | FR-021 | Inspección + Prueba | Con la configuración por defecto el servidor enlaza solo `127.0.0.1`; una petición con un `Host` o un origen fuera de la lista blanca es rechazada, un dominio saliente no permitido se bloquea y un valor inválido del host, del puerto o de la lista detiene el arranque. |
| FR-024 | AC-032 | Solicitud de actualización del usuario (2026-11-16) | FR-017, FR-021 | Prueba | `DELETE` sobre un trabajo en curso lo deja en `CANCELLED` conservando las claves ya `DESCARGADO` y cerrando el navegador; sobre uno terminado responde `409` `JOB_ALREADY_FINISHED`; sobre un `job_id` inexistente, `404` `JOB_NOT_FOUND`. |
| FR-025 | AC-033 | Solicitud de actualización del usuario (2026-11-16) | FR-010, FR-021 | Prueba | `POST .../retry` sobre un trabajo con claves `FALTANTE` crea un trabajo nuevo que consulta solo esas claves, sin abrir el portal ni pedir la clave del SRI; sobre uno sin `FALTANTE` responde `409` `JOB_NOT_RETRYABLE`. |
| FR-026 | AC-034 | Solicitud de actualización del usuario (2026-11-16) | FR-005, FR-011, FR-021 | Prueba | Con claves en distintos estados: en `PENDING` solo se consultan las nuevas y las `FALTANTE`; en `FAILED_ONLY` solo las `FALTANTE` y `NO_AUTORIZADO`; en `ALL` se consultan todas las válidas, los XML y PDF se vuelven a guardar y la base local y el Excel quedan completos sin duplicados; un `download_mode` desconocido responde `422` `INVALID_PARAMETERS`; las claves `INVÁLIDA` no se consultan en ningún modo. |

## 13. Riesgos

| ID | Riesgo | Probabilidad | Impacto | Mitigación | Relacionado con |
| -- | ------ | -------------- | ------- | ----------- | ------------------ |
| R-01 | El SRI cambia el portal (URLs, selectores, flujo) | Alta | Alto | Selectores en un solo archivo; prueba periódica contra el portal real | FR-002, FR-003, NFR-006 |
| R-02 | El web service limita la antigüedad de los comprobantes consultables | Media | Alto | Decidido: se reportan como `FALTANTE`/`FUERA_DE_RANGO` con el mensaje del SRI (FR-014, FR-020); confirmar el mensaje exacto con claves antiguas en LAB-001 | FR-005, FR-020, NFR-002 |
| R-03 | El captcha se vuelve más frecuente o agresivo | Media | Medio | Lo resuelve el contador; sesión persistente por cliente | FR-002 |
| R-04 | El SRI está lento, caído o responde con redirecciones transitorias (observado en LAB-001) | Alta | Medio | Reintentos con espera creciente y reanudación por clave | NFR-003, FR-011 |
| R-05 | La sesión de cada cliente queda guardada en el PC del contador | Media | Medio | Perfil en `%LOCALAPPDATA%`; opción para borrar la sesión diferida (2.6) | FR-002 |
| R-06 | El RIDE generado difiere del oficial | Baja | Medio | Lista de chequeo por tipo comparada con RIDE oficiales | FR-008 |
| R-07 | El antivirus o SmartScreen bloquea el ejecutable | Media | Medio | Documentar cómo permitirlo; firma de código opcional (de pago) a futuro | NFR-005 |
| R-08 | El filtro del portal no es por mes de emisión (p. ej. por autorización) | Media | Bajo | Cada clave se cuenta en su mes de emisión según la propia clave (BR-04), así el Resumen cuadra con cualquier filtro; confirmar el filtro en un laboratorio del portal | FR-003, BR-04 |
| R-09 | Otro proceso del equipo llama a la API local | Baja | Medio | Por defecto solo `127.0.0.1`, lista blanca de hosts y orígenes (NFR-007) y token Bearer obligatorio (FR-022) | FR-021, FR-022, NFR-007 |
| R-10 | En v1 cualquier token no vacío es válido: la API no distingue usuarios | Media | Medio | Mitigado por el host local por defecto y la lista blanca de hosts (NFR-007); sustituir `TokenValidator` por la validación real antes de exponer la API fuera del equipo | FR-022 |

## 14. Enlaces y archivos de apoyo

- **Requerimiento original:** [`references/raw-requirement.md`](references/raw-requirement.md)
- **Resolución de la validación externa:** [`references/raw-requirement-02-validacion-externa.md`](references/raw-requirement-02-validacion-externa.md) · [segunda validación](references/raw-requirement-03-segunda-validacion.md)
- **Comprobantes antiguos:** [`references/raw-requirement-04-comprobantes-antiguos.md`](references/raw-requirement-04-comprobantes-antiguos.md)
- **Tercera validación:** [`references/raw-requirement-05-tercera-validacion.md`](references/raw-requirement-05-tercera-validacion.md)
- **API local:** [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md) · [estándares de API](../../../../standards/api.md)
- **Laboratorio del web service:** [LAB-001](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md)
- **Propuestas:** [propuesta de negocio](../../../../propuestas/propuesta-descarga-facturas-sri.md) · [arquitectura de la solución](../../../../propuestas/arquitectura-solucion.md)

## 15. Historias de usuario derivadas

| US-XXX | Título | FR-XXX cubiertos |
| ------ | ------ | ----------------- |
| [US-001](../../user-stories/US-001-api-local-token-errores/README.md) | Servidor de API local con token Bearer y errores uniformes | FR-021 (servidor y `/health`), FR-022, FR-023, NFR-007, NFR-004 (token) |
| [US-002](../../user-stories/US-002-crear-consultar-trabajos-descarga/README.md) | Crear y consultar trabajos de descarga | FR-001, FR-012, FR-019, FR-021 (trabajos), FR-026 (parámetro), NFR-004 (clave) |
| [US-003](../../user-stories/US-003-cancelar-reintentar-trabajos/README.md) | Cancelar y reintentar trabajos de descarga | FR-017, FR-024, FR-025, FR-010 (reintento) |
| [US-004](../../user-stories/US-004-bitacora-mensual-bot/README.md) | Bitácora mensual del bot con capturas en errores | FR-013 |
| [US-005](../../user-stories/US-005-sesion-reutilizable-portal/README.md) | Sesión reutilizable del portal SRI en Línea | FR-002, FR-018, NFR-006 |
| [US-006](../../user-stories/US-006-listado-claves-por-tipo/README.md) | Listado de claves de acceso recibidas por tipo de comprobante | FR-003, FR-004 |
| [US-007](../../user-stories/US-007-descarga-xml-por-clave/README.md) | Descarga y guardado del XML autorizado por clave de acceso | FR-005, FR-006, FR-014, FR-016, FR-020, NFR-003 |
| [US-008](../../user-stories/US-008-ejecutor-real-conciliacion/README.md) | Ejecutor real de descargas: conciliación, reanudación y modos | FR-010, FR-011, FR-017, FR-019, FR-026 |
| [US-009](../../user-stories/US-009-base-local-excel-factura/README.md) | Base local y Excel mensual con Factura (01) como primer tipo | FR-007, FR-009, FR-015 (tipo 01) |
| [US-010](../../user-stories/US-010-ride-pdf-factura/README.md) | RIDE en PDF de la factura (01) | FR-008 (tipo 01) |
| [US-011](../../user-stories/US-011-liquidacion-compra/README.md) | Liquidación de compra (03): descarga, Excel y RIDE | FR-007, FR-008, FR-009 (tipo 03) |
| [US-012](../../user-stories/US-012-nota-credito/README.md) | Nota de crédito (04): descarga, Excel y RIDE | FR-007, FR-008, FR-009 (tipo 04) |
| [US-013](../../user-stories/US-013-nota-debito/README.md) | Nota de débito (05): descarga, Excel y RIDE | FR-007, FR-008, FR-009 (tipo 05) |
| [US-014](../../user-stories/US-014-retencion/README.md) | Comprobante de retención (07): descarga, Excel y RIDE | FR-007, FR-008, FR-009 (tipo 07) |

## Observaciones

- **Pendiente (guía de remisión, 06):** el portal no ofrece ese tipo en el listado de recibidos (LAB-002), por lo que FR-007 a FR-009 para guías quedan sin historia hasta decidir cómo obtener sus claves.
- **Resuelto (2026-11-17):** [LAB-002](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md) y
  [LAB-003](../../../../../tests/laboratorios/LAB-003-prueba-integral/README.md) confirmaron contra el portal real el formato
  del listado `.txt` (tabuladores, Latin-1, 12 columnas, clave en `CLAVE_ACCESO`) y los filtros (año, mes, día y tipo; por
  fecha de emisión). El selector del portal usa códigos propios (`1` factura, `2` liquidación de compra, `3` nota de crédito,
  `4` nota de débito, `6` retención), distintos de los del SRI.
- Comprobantes que el web service no entrega por su fecha (posible límite de antigüedad, R-02): **decidido**,
  se reportan como `FALTANTE` con motivo `FUERA_DE_RANGO` y el mensaje del SRI (FR-014, FR-020). Queda por
  confirmar en [LAB-001](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md), con claves
  reales antiguas, el texto exacto del mensaje; no bloquea Ready.
- **Actualización 2026-11-16 (API HTTP local):** la consola se reemplaza por la API de ADR-006. Decisiones del usuario: reintento de `FALTANTE` mediante endpoint aparte (FR-025), cancelación con `DELETE` (FR-024) y rechazo siempre de identificaciones con dígito verificador inválido (FR-001). Supuestos pendientes de confirmar: el estado de los trabajos vive en memoria y se pierde al reiniciar; `CAPTCHA_TIMEOUT`, `STORAGE_ERROR`, `JOB_ALREADY_FINISHED`, `JOB_NOT_RETRYABLE` e `INTERNAL_ERROR` se agregan al catálogo y deben incorporarse al ADR-006 y al estándar de API; los nombres definitivos de los campos van en el contrato de `/design-define`.
- **Decisiones del 2026-11-16 (contrato técnico):** puerto por defecto `8765`, configurable; se agregan `ROUTE_NOT_FOUND` (404) y `METHOD_NOT_ALLOWED` (405); `INTERNAL_ERROR` también puede informarse en el campo `error` de un trabajo `FAILED`; las rutas de salida del resumen son absolutas (el ocultamiento del RUC aplica a logs y bitácora); la carpeta de destino y la de logs se configuran al arrancar el servidor (se intentan crear y, si no es posible, el servidor no arranca). El contrato técnico propone además nombres de campos, pasos de progreso y estados de clave en inglés, pendientes de confirmar al planificar: [contrato de la API](../../../../architecture/api-descargas/README.md).
- **Ajuste del 2026-11-16 (período y rutas):** el período se recibe como fechas `date_from`/`date_to` (`AAAA-MM-DD`), con recorte al día actual dentro del mes actual y máximo de 12 meses; el bot recorre mes a mes y día a día. El tipo de comprobante es obligatorio y no hay valor por defecto. El destino de los archivos y los logs son configurables al arrancar el servidor y no van en la API; la estructura `<destino>\<identificación>\<AAAA-MM>\` (sección 9.1) y la de logs de ADR-005 no cambian. Un `409` `JOB_IN_PROGRESS` incluye el avance del trabajo en curso en `error.details`.
- **Ajuste del 2026-11-16 (modos de descarga):** se agrega el parámetro `download_mode` con tres modos (`PENDING` por defecto, `FAILED_ONLY` y `ALL`) para permitir la carga inicial de un usuario nuevo y la corrección de faltantes o no autorizados; el límite de 12 meses por trabajo se mantiene (la aplicación consumidora encadena trabajos, uno a la vez). La implementación de cada modo se entrega en las historias de descarga real.
- **Ajuste del 2026-11-16 (host configurable y lista blanca):** NFR-007 deja de fijar el host: host y puerto se leen del entorno ([ADR-010](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md), WI-002) y el acceso se limita con la lista blanca de hosts, orígenes CORS y dominios salientes ([ADR-011](../../../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md), WI-003). Decisión del usuario: se rechazan los hosts no listados en lugar de solo advertir. Afecta a AC-001 de US-001 y a TC-001 y TC-002, que deben revisarse; el AC-031 conserva su identificador.
- Las decisiones de openpyxl, ReportLab + python-barcode y PyInstaller se registrarán como ADR al implementarse.
- El modelo detallado de la base local se documenta con `/design-define` antes de implementar FR-007.

## Validación

### Definition of Ready (DoR)

| Criterio DoR | Estado | Notas |
| ------------ | ------ | ----- |
| Stack tecnológico resuelto | Met | Decidido por el usuario; ADR-001 a ADR-006 más tres piezas estándar. |
| Repositorios y proyecto base definidos | Met | App-Contable, existente. |
| Objetivos y métricas de éxito definidos | Met | OB-01 y OB-02. |
| Requisitos funcionales completos y priorizados | Met | FR-001 a FR-026, aprobados. |
| Requisitos no funcionales revisados, priorizados y con umbral | Met | NFR-001 a NFR-007 con umbral y condiciones de medición. |
| Interfaces externas revisadas | Met | API HTTP local, portal SRI, web service, Edge, HTTPS. |
| Requisitos de datos formalizados | Met | Sección 9 y 9.1. |
| Cumplimiento normativo trazado | Met | LOPDP, ficha técnica del SRI, términos del portal. |
| Diseño de interfaz revisado | N/A | API HTTP; sin pantallas en esta versión. |
| Criterios de aceptación (AC-XXX) completos | Met | AC-001 a AC-034. |
| Método de verificación asignado | Met | Todos los AC con método. |
| Riesgos identificados | Met | R-01 a R-10. |
| Alcance y fuera de alcance claros | Met | Sección 1.2. |
| Sin aclaraciones pendientes | Met | LAB-002 y LAB-003 concluidos. |
| Validación final (Ola 3) superada | Partial | Dos validaciones externas sin hallazgos graves; la segunda dejó 10 puntos medios/bajos, ya resueltos. Pendiente una validación final tras cerrar los comprobantes antiguos y la actualización a API (FR-021 a FR-025, NFR-007). |
