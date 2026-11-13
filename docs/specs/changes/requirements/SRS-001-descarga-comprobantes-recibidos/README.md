---
id: SRS-001
type: srs
status: Draft
created: 2026-11-13
updated: 2026-11-13
---

# SRS-001: Descarga de comprobantes electrónicos recibidos del SRI

## 1. Introducción

### 1.1 Propósito

Hoy un contador descarga a mano, uno por uno, los comprobantes electrónicos recibidos de cada cliente
desde el portal SRI en Línea, lo que toma horas por cliente y por mes y es propenso a omisiones. Este
requerimiento define un motor local que, con la identificación (RUC o cédula), la clave y un rango de
meses, descarga todos los comprobantes recibidos del período, los organiza y entrega XML, PDF (RIDE) y un
Excel por mes, más un reporte que garantiza que no falte ninguno.

### 1.2 Alcance del producto

Motor de descargas `sri_descargas` que se ejecuta en el PC del contador (Windows) como ejecutable de
consola. Cubre: ingreso de datos por ejecución, inicio de sesión en SRI en Línea, obtención del listado de
claves de acceso, descarga de XML autorizados, almacenamiento local, generación de RIDE y Excel,
conciliación, reintento, reanudación y bitácora.

**Fuera de alcance:**

- Interfaz gráfica (ventana de escritorio): se aborda en un requerimiento posterior.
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
- **`<destino>`:** carpeta raíz de salida; por defecto `Documentos\AppContable`.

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
| `FALTANTE` | No se obtuvo el XML; lleva un motivo. **Único estado que se reintenta.** | Resumen y hoja No descargados |
| `INVÁLIDA` | La clave del listado no tiene 49 dígitos o falla el dígito verificador. Definitivo. | Resumen, hoja No descargados y bitácora |

Motivos de `FALTANTE`: `NO_ENCONTRADO` (el web service no tiene el comprobante), `RED_AGOTADA` (se agotaron
los reintentos), `FUERA_DE_RANGO` (el web service rechaza la fecha; ver Observaciones), `XML_INVALIDO` (la
respuesta o el comprobante no son XML válido).

#### Resultado final de una ejecución

| Resultado | Cuándo | Código de salida del ejecutable |
|---|---|---|
| `COMPLETADO` | Todas las claves válidas en `DESCARGADO` o `NO_AUTORIZADO` | 0 |
| `COMPLETADO_CON_FALTANTES` | Terminó, pero quedan claves en `FALTANTE` | 1 |
| `FALLIDO` | Error irrecuperable (inicio de sesión rechazado, captcha sin resolver, disco lleno, portal no disponible tras los reintentos) | 2 |
| `INTERRUMPIDO` | El contador presionó Ctrl+C | 130 |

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
forma independiente (consola) y deja los datos en una base local que consumirá la futura aplicación de
escritorio con licencias. Convive con dos sistemas externos del SRI: el portal SRI en Línea (con
credenciales y captcha) y el web service público de autorización (sin credenciales). La estrategia está
decidida en [ADR-001](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md).

### 2.2 Funciones del producto

- Recibir por ejecución los datos de un cliente (identificación, clave, rango de meses, tipos, destino).
- Iniciar sesión en el portal y obtener el listado de claves de acceso por mes y tipo.
- Descargar el XML autorizado de cada clave que aún no esté descargada.
- Guardar y leer los comprobantes; generar PDF (RIDE) y un Excel por mes.
- Conciliar el listado con lo descargado, reportar faltantes, reintentar y reanudar.
- Registrar cada paso en una bitácora mensual con capturas de pantalla en los errores.

### 2.3 Restricciones del producto

- Ejecución 100 % local en el PC del contador; las credenciales nunca salen del equipo (ver sección 10).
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
- El código de producción no escribe en consola fuera de la interfaz de consola
  ([`observability/CR-007`](../../../../standards/observability.md#criterios-de-cumplimiento)).

### 2.4 Características de los usuarios y escenarios de uso

- **Contador:** es el usuario final del ejecutable (cliente del negocio App-Contable). Gestiona varios
  clientes; nivel técnico básico-medio; uso mensual por cliente (cierre mensual) y anual (gastos
  personales). Ingresa las credenciales del cliente en cada ejecución.

| ID | Actor | Escenario | Resultado esperado | FR-XXX relacionados |
| -- | ----- | --------- | ------------------ | ------------------- |
| SC-01 | Contador | Al cierre del mes, elige a un cliente, ingresa su identificación, clave y el mes, y ejecuta la descarga; si aparece un captcha, lo resuelve en la ventana de Edge. | Tiene en `<destino>\<identificación>\<AAAA-MM>\` los XML, PDF y el Excel del mes, y el resumen indica 100 % conciliado. | FR-001 a FR-013 |
| SC-02 | Contador | Para la declaración anual de gastos personales, descarga enero a diciembre de un cliente. | Obtiene los 12 meses en una sola ejecución, con un Excel por mes y el resumen conciliado. | FR-001, FR-003, FR-009, FR-010 |
| SC-03 | Contador | La descarga se corta (se va la luz o internet, o presiona Ctrl+C) y vuelve a ejecutar con los mismos datos. | El motor continúa: solo pide las claves no descargadas y no duplica nada. | FR-005, FR-011, FR-017 |
| SC-04 | Contador | Días después repite el mismo mes para traer comprobantes que llegaron tarde o que quedaron faltantes. | Solo se descargan los nuevos y los faltantes, y el Excel del mes se regenera completo. | FR-005, FR-009, FR-010 |

### 2.5 Supuestos y dependencias

| Capacidad | Supuesto | Origen |
| --------- | -------- | ------ |
| Autenticación | Ya existe / se reutiliza — la del portal SRI en Línea; el motor no tiene usuarios propios | SRI |
| Auditoría / logging | Está en el alcance de este SRS | Se construye en este requerimiento (FR-013, [ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md)) |

- El PC del contador tiene Windows 10/11 de 64 bits con Microsoft Edge instalado y conexión a internet.
- El portal permite descargar el listado de comprobantes recibidos en `.txt` por mes de emisión y tipo
  (a confirmar contra el portal real en un laboratorio del portal).
- El web service de autorización entrega el XML autorizado con solo la clave de acceso (confirmado en
  [LAB-001](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md) para la llamada;
  pendiente para comprobantes antiguos).

### 2.6 Requisitos diferidos a futuras versiones

| Requisito | Motivo del diferimiento | Versión objetivo |
| --------- | ------------------------- | ------------------ |
| Interfaz gráfica de escritorio | Primero se valida el motor por consola | v2 |
| Varios clientes por ejecución | Decisión de negocio: uno a la vez | Por definir |
| Excel consolidado de un rango | Decisión de negocio: un Excel por mes | Por definir |
| Opción para borrar la sesión guardada de un cliente | Mitigación de R-05 | Por definir |

### 2.7 Fases de entrega

| Fase | Contenido (FR-XXX) | Criterio de salida | Fecha objetivo |
| ---- | ------------------ | ------------------ | -------------- |
| v1 | FR-001 a FR-019 | AC-001 a AC-026 cumplidos y ejecutable probado en un Windows limpio | Por definir |

## 3. Stack tecnológico

<!-- srs:stack-mode=decided -->
**Modo de resolución:** Definido por el usuario

| Capa | Tecnología | Justificación |
| ---- | ---------- | -------------- |
| Lenguaje y entorno | Python 3.12, pip + venv | [ADR-003](../../../../adr/ADR-003-stack-python-pip-venv.md) |
| Arquitectura | Hexagonal (puertos y adaptadores), paquete `sri_descargas` | [ADR-002](../../../../adr/ADR-002-arquitectura-hexagonal.md) |
| Automatización del portal | Playwright + Microsoft Edge del sistema | [ADR-001](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) |
| Web service SOAP | httpx + lxml (cliente propio) | [ADR-004](../../../../adr/ADR-004-cliente-soap-propio-httpx-lxml.md) |
| Base de datos local | SQLite (biblioteca estándar) | [Arquitectura de la solución](../../../../propuestas/arquitectura-solucion.md) |
| Excel | openpyxl | Opción estándar gratuita (decisión del usuario); se registra como ADR al implementarla |
| PDF (RIDE) | ReportLab + python-barcode (código de barras de la clave) | Opción estándar gratuita (decisión del usuario); se registra como ADR al implementarla |
| Ejecutable | PyInstaller | Opción estándar gratuita (decisión del usuario); se registra como ADR al implementarla |
| Bitácora | Módulo propio, `.log` + `.jsonl` mensuales | [ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md) |

**Decisiones pendientes:** Ninguna de stack. (La vía de respaldo para XML no disponibles en el web service es una decisión funcional pendiente: ver Observaciones.)

## 4. Repositorios e implementación

| Repositorio | Tipo | Proyecto base | Notas |
| ----------- | ---- | -------------- | ----- |
| [App-Contable](https://github.com/spatriciopk-byte/App-Contable) | Existente (con cambios) | No aplica | Rama base `main`. Cambios en el paquete `src/sri_descargas/`. Seguir [AGENTS.md](../../../../../AGENTS.md) y los [estándares](../../../../standards/README.md). |

## 5. Requisitos funcionales

| ID | Categoría | Prioridad | Estado | Enunciado |
| -- | --------- | --------- | ------ | --------- |
| FR-001 | Interacción de usuario | Alta | Approved | El sistema DEBE solicitar en cada ejecución: (a) identificación del cliente: DEBE rechazar lo que no sea numérico de 10 dígitos (cédula) o 13 dígitos terminados en `001` (RUC); si el dígito verificador no cuadra (cédula módulo 10; RUC según sea de persona natural, sociedad privada o sociedad pública), DEBE advertir y PUEDE continuar si el contador lo confirma; (b) clave del SRI, sin mostrarla al escribir; (c) rango de meses desde–hasta, de máximo 12 meses, que puede incluir el mes en curso pero no meses futuros; (d) tipos de comprobante mediante un menú numerado, donde Enter selecciona todos; (e) carpeta `<destino>`, por defecto `Documentos\AppContable`. La clave NO DEBE guardarse. |
| FR-002 | Integraciones | Alta | Approved | El sistema DEBE iniciar sesión en SRI en Línea reutilizando la sesión guardada de esa identificación si sigue vigente (vigente = al abrir «Comprobantes electrónicos recibidos» no aparece el formulario de inicio de sesión). Si aparece un captcha, DEBE pausar y esperar hasta 5 minutos a que el contador lo resuelva; si no se resuelve, DEBE terminar con error. |
| FR-003 | Integraciones | Alta | Approved | Por cada mes de emisión y tipo seleccionados, el sistema DEBE obtener del portal el listado de comprobantes recibidos (reporte `.txt`) y DEBE conservarlo tal como llegó en `<destino>\<identificación>\<AAAA-MM>\listados\`. Si el portal indica que no hay comprobantes, DEBE registrar el mes y tipo con 0 comprobantes y NO DEBE tratarlo como error. |
| FR-004 | Procesamiento de datos | Alta | Approved | El sistema DEBE extraer las claves de acceso del listado, marcar como `INVÁLIDA` las que no tengan 49 dígitos o fallen el dígito verificador módulo 11, y registrar cada clave válida una sola vez. |
| FR-005 | Integraciones | Alta | Approved | El sistema DEBE obtener del web service de autorización del SRI el XML autorizado de cada clave válida que aún no tenga estado o esté en `FALTANTE` para ese cliente; NO DEBE volver a consultar claves en `DESCARGADO`, `NO_AUTORIZADO` o `INVÁLIDA`. |
| FR-006 | Procesamiento de datos | Alta | Approved | El sistema DEBE guardar cada XML autorizado en `<destino>\<identificación>\<AAAA-MM>\xml\<clave>.xml`, donde `AAAA-MM` es el mes de emisión del comprobante. |
| FR-007 | Procesamiento de datos | Alta | Approved | El sistema DEBE leer cada XML y almacenar en la base local los datos del comprobante (tipo, emisor, fechas, totales, estado), su detalle y sus impuestos, para que otras aplicaciones los consuman. |
| FR-008 | Salidas del sistema | Media | Approved | El sistema DEBE generar el PDF (RIDE) de cada comprobante `DESCARGADO` en `<destino>\<identificación>\<AAAA-MM>\pdf\<clave>.pdf`, con el contenido obligatorio que la ficha técnica del SRI define para su tipo (factura, nota de crédito, nota de débito y liquidación de compra; comprobante de retención; guía de remisión) y el código de barras de la clave de acceso. |
| FR-009 | Salidas del sistema | Alta | Approved | El sistema DEBE generar un Excel por mes en `<destino>\<identificación>\<AAAA-MM>\comprobantes_<identificación>_<AAAA-MM>.xlsx` con las hojas definidas en la sección 9.1 (Comprobantes, Detalle IVA, Retenciones, Guías, Resumen, No descargados). Al repetir un mes, DEBE regenerarlo con todos los comprobantes de ese mes guardados en la base local, de todos los tipos, aunque en esa ejecución se hayan elegido menos tipos. |
| FR-010 | Flujos de proceso | Alta | Approved | El sistema DEBE asignar a cada clave del listado un estado final (`DESCARGADO`, `NO_AUTORIZADO`, `FALTANTE` con motivo, o `INVÁLIDA`; ver 1.3), reportar los no descargados en la hoja No descargados y en el resumen de consola y, si hay claves en `FALTANTE`, DEBE preguntar una sola vez al terminar si reintentarlas; al aceptar, DEBE consultar solo las claves en `FALTANTE`. |
| FR-011 | Flujos de proceso | Alta | Approved | El sistema DEBE reanudar por clave: en cualquier ejecución de un cliente, DEBE volver a consultar los listados de los meses pedidos y DEBE descargar solo las claves sin estado o en `FALTANTE`, sin duplicar comprobantes, aunque el rango o los tipos difieran de la ejecución anterior. |
| FR-012 | Interacción de usuario | Media | Approved | El sistema DEBE mostrar en la consola el paso en curso, el progreso de la descarga (descargados / total) y, al terminar, un resumen con los totales por estado, los faltantes y las rutas de salida. |
| FR-013 | Flujos de proceso | Alta | Approved | El sistema DEBE registrar cada paso en la bitácora mensual, con captura de pantalla solo en los eventos de error, según [ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md) y el [estándar de observabilidad](../../../../standards/observability.md). |
| FR-014 | Reglas de negocio | Alta | Approved | El sistema DEBE marcar como `NO_AUTORIZADO`, con el estado devuelto por el SRI, las claves cuyo estado no sea `AUTORIZADO`; DEBE mostrarlas en el resumen y en la hoja No descargados, y NO DEBE incluirlas en las hojas de comprobantes ni generar su PDF. |
| FR-015 | Flujos de proceso | Media | Approved | Si el Excel del mes está abierto o bloqueado, el sistema DEBE guardarlo como `comprobantes_<identificación>_<AAAA-MM>_<HHMMSS>.xlsx` y avisar al contador de la ruta usada. |
| FR-016 | Procesamiento de datos | Media | Approved | Si en `xml\` existe el XML de una clave que no está registrada como `DESCARGADO`, el sistema DEBE validarlo y registrarlo sin volver a descargarlo; si no es un XML autorizado válido, DEBE descargarlo de nuevo. |
| FR-017 | Flujos de proceso | Alta | Approved | Ante una interrupción del contador (Ctrl+C) o un error irrecuperable (por ejemplo, disco lleno), el sistema DEBE conservar el estado de cada clave ya procesada, cerrar el navegador y registrar el fin de la ejecución como `INTERRUMPIDO` o `FALLIDO`. |
| FR-018 | Reglas de negocio | Alta | Approved | Si el portal rechaza la identificación o la clave, el sistema DEBE informar al contador y terminar sin reintentar el inicio de sesión, para no provocar el bloqueo de la cuenta del cliente. |
| FR-019 | Salidas del sistema | Media | Approved | Al terminar, el sistema DEBE informar el resultado de la ejecución (`COMPLETADO`, `COMPLETADO_CON_FALTANTES`, `FALLIDO` o `INTERRUMPIDO`), registrarlo en la bitácora y terminar con el código de salida de la sección 1.3. |

## 6. Requisitos no funcionales

| ID | Categoría | Prioridad | Estado | Enunciado |
| -- | --------- | --------- | ------ | --------- |
| NFR-001 | Eficiencia de rendimiento | Alta | Approved | La descarga de un mes de ~200 comprobantes DEBE completarse en menos de 5 minutos, sin contar el inicio de sesión ni el captcha, medida con una conexión de al menos 10 Mbps, sin errores del SRI, como promedio de 3 corridas. |
| NFR-002 | Idoneidad funcional | Alta | Approved | El 100 % de las claves válidas del listado DEBEN terminar en `DESCARGADO`, `NO_AUTORIZADO` o `FALTANTE` con motivo (claves válidas = descargados + no autorizados + faltantes). |
| NFR-003 | Fiabilidad | Alta | Approved | Ante tiempo de espera agotado, error de conexión o respuesta HTTP 5xx o 429 del web service, el sistema DEBE reintentar cada clave hasta 6 veces con esperas de 1, 2, 4, 8, 16 y 32 segundos; agotados los reintentos, DEBE marcarla `FALTANTE` con motivo `RED_AGOTADA`. NO DEBE reintentar otras respuestas. NO DEBE superar 5 consultas simultáneas al web service. En el portal DEBE reintentar cada paso hasta 2 veces antes de terminar con error. |
| NFR-004 | Seguridad | Alta | Approved | La clave del SRI DEBE existir solo en memoria durante la ejecución: NO DEBE escribirse en disco, bitácora, base local, Excel, mensajes de error ni en el perfil del navegador (gestor de contraseñas y autocompletado desactivados). |
| NFR-005 | Portabilidad | Alta | Approved | El sistema DEBE ejecutarse en Windows 10 y 11 de 64 bits con Microsoft Edge instalado, sin requerir Python ni otras instalaciones (ejecutable autocontenido). |
| NFR-006 | Mantenibilidad | Media | Approved | Adaptar el sistema a un cambio de URLs o selectores del portal DEBE requerir modificar un solo archivo. |

## 7. Reglas de negocio

- **BR-01:** El sistema DEBE procesar un solo cliente por ejecución y NO DEBE guardar sus credenciales; el contador DEBE ingresarlas en cada ejecución → relacionado con FR-001, NFR-004.
- **BR-02:** Un comprobante se identifica por su clave de acceso: la misma clave NO DEBE descargarse ni registrarse dos veces para el mismo cliente → relacionado con FR-004, FR-005, FR-011, FR-016.
- **BR-03:** El período solicitado NO DEBE superar 12 meses ni incluir meses futuros; el mes en curso PUEDE incluirse → relacionado con FR-001.
- **BR-04:** El período se interpreta por **mes de emisión** del comprobante. Cada clave DEBE contarse, archivarse y aparecer en el Excel del mes de emisión que indica la propia clave (dígitos 1–8), sin importar en qué listado mensual apareció; el mes del listado solo determina dónde se archiva el `.txt` → relacionado con FR-003, FR-006, FR-009, FR-010.
- **BR-05:** Las notas de crédito reducen los totales: en la hoja Comprobantes sus valores DEBEN mostrarse en negativo y DEBEN restar en los totales del Resumen → relacionado con FR-009.

## 8. Interfaces externas

### 8.1 Interfaces de usuario

- **Consola (línea de comandos) de Windows:** solicita los datos de forma interactiva, oculta la clave al
  escribirla, ofrece el menú numerado de tipos, muestra el progreso, el resumen y la pregunta de
  reintento, todo en español. La ventana del navegador permanece visible para que el contador vea el
  avance y resuelva el captcha.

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

- **HTTPS** hacia los dominios del SRI (`*.sri.gob.ec`); SOAP 1.1 sobre HTTPS para el web service. El
  sistema no se comunica con ningún otro servidor.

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
| Credenciales | Identificación y clave del SRI | Solo en memoria durante la ejecución; nunca persistidas | — |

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
| Detalle IVA | Una fila por comprobante y tarifa de IVA | Clave de acceso · Tipo · Número · Código de tarifa · % IVA · Base imponible · Valor IVA |
| Retenciones | Comprobantes de retención `DESCARGADO`, una fila por impuesto retenido | Fecha de emisión · RUC agente de retención · Razón social · Número · Impuesto (renta / IVA / ISD) · Código de retención · Base imponible · % retención · Valor retenido · Documento sustento · Clave de acceso |
| Guías | Guías de remisión `DESCARGADO`, una fila por destinatario | Fecha de emisión · RUC emisor · Razón social · Número · Fecha inicio y fin de transporte · Transportista · Destinatario · Motivo de traslado · Clave de acceso |
| Resumen | Conciliación del mes | Por tipo: claves en listado · Inválidas · Descargados · No autorizados · Faltantes · Fecha de la última consulta del tipo; fila de totales; totales de Base 0 %, Base gravada, IVA y Total de la hoja Comprobantes (las notas de crédito restan, BR-05) |
| No descargados | Claves que no llegaron a `DESCARGADO` | Clave de acceso · Tipo · Estado (`NO_AUTORIZADO`, `FALTANTE`, `INVÁLIDA`) · Motivo o estado del SRI · Intentos |

Las notas de crédito se muestran con sus valores en negativo (BR-05). El Total de cada fila es el
`importeTotal` del XML (en negativo para notas de crédito); la suma de las tarifas de una fila de
Comprobantes coincide con las filas de ese comprobante en Detalle IVA.

## 10. Cumplimiento normativo

| Normativa / estándar | Requisito relacionado | Cómo se cumple |
| ----------------------- | ------------------------ | ----------------- |
| LOPDP — seguridad y confidencialidad de datos personales | NFR-004, BR-01 | La clave solo existe en memoria; las credenciales nunca salen del equipo; nada se envía a servidores propios. |
| LOPDP — minimización de datos en registros | FR-013 | La bitácora no registra la contraseña y oculta parcialmente el RUC ([estándar de observabilidad](../../../../standards/observability.md)). |
| Ficha técnica de comprobantes electrónicos del SRI | FR-004, FR-008 | Validación módulo 11 de la clave de acceso; el RIDE incluye el contenido obligatorio de su tipo y el código de barras de la clave. |
| Términos de uso del portal del SRI | FR-002, FR-018 | El captcha lo resuelve una persona; no se usan servicios de resolución automática ([`security/CR-003`](../../../../standards/security.md#criterios-de-cumplimiento)); no se reintenta un inicio de sesión rechazado. |

## 11. Diseño de interfaz (wireframes)

<!-- srs:ui-required=false -->
**¿Requiere diseño de interfaz?** No — esta versión es de consola (sección 8.1); la ventana de escritorio se especificará en un requerimiento posterior.

## 12. Verificación y trazabilidad

| ID | AC | Origen | Depende de | Método de verificación | Criterio de aceptación / verificación |
| -- | -- | ------ | ----------- | -------------------------- | --------------------------- |
| FR-001 | AC-001 | [`raw-requirement.md`](references/raw-requirement.md), [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | Ninguna | Prueba | Una identificación no numérica o de longitud distinta de 10/13, un rango de más de 12 meses o un mes futuro se rechazan con un mensaje en español antes de abrir el navegador; un dígito verificador que no cuadra muestra una advertencia y continúa solo si el contador lo confirma; el mes en curso se acepta; con Enter en el menú quedan seleccionados los 6 tipos. |
| FR-002 | AC-002 | [`raw-requirement.md`](references/raw-requirement.md) | FR-001 | Demostración | Con sesión vigente no se muestra el formulario de login; ante un captcha la ejecución se pausa hasta que se resuelve; si pasan 5 minutos sin resolverse, termina con un evento de error y su captura. |
| FR-003 | AC-003 | [`raw-requirement.md`](references/raw-requirement.md) | FR-002 | Demostración | Existe un `.txt` original en `listados\` por cada mes y tipo con comprobantes; los meses y tipos sin comprobantes figuran con 0 en el Resumen y en la bitácora, sin evento de error. |
| FR-004 | AC-004 | [`raw-requirement.md`](references/raw-requirement.md) | FR-003 | Prueba | Con un listado que contiene claves inválidas y duplicadas, las inválidas quedan en estado `INVÁLIDA` y cada clave válida se registra una sola vez. |
| FR-005 | AC-005 | [`raw-requirement.md`](references/raw-requirement.md) | FR-004 | Prueba | Al repetir el mismo período, se hacen 0 consultas al web service para claves en `DESCARGADO`. |
| FR-006 | AC-006 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-005 | Prueba | Cada XML queda en `<destino>\<identificación>\<AAAA-MM>\xml\<clave>.xml` según su mes de emisión. |
| FR-007 | AC-007 | [`raw-requirement.md`](references/raw-requirement.md) | FR-006 | Prueba | Para comprobantes de muestra de cada uno de los 6 tipos, los datos almacenados coinciden con el XML: emisor, fechas, bases, IVA y total (o valores retenidos en retenciones). |
| FR-008 | AC-008 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-007 | Inspección + Prueba | Existe un PDF por comprobante `DESCARGADO`; para cada tipo, una lista de chequeo del contenido obligatorio de la ficha técnica comparada con un RIDE real del mismo tipo recibido por correo (anonimizado) queda completa; el código de barras decodifica la clave de acceso. |
| FR-009 | AC-009 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-007, FR-010 | Prueba | El Excel del mes tiene las 6 hojas de la sección 9.1; las filas corresponden a todos los `DESCARGADO` del mes de emisión guardados en la base (aunque la ejecución haya elegido menos tipos); las notas de crédito aparecen en negativo y restan; los conteos del Resumen cuadran con las hojas de detalle y con No descargados; por cada comprobante, Detalle IVA suma lo mismo que su Base gravada e IVA. |
| FR-010 | AC-010 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-004, FR-005 | Prueba | Cada clave termina con un estado final; los no descargados aparecen con su motivo o estado (1.3); la pregunta de reintento aparece una sola vez y, al aceptarla, solo se consultan las claves `FALTANTE` (0 consultas para `NO_AUTORIZADO` o `INVÁLIDA`). |
| FR-011 | AC-011 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-005 | Prueba | Si se interrumpe a mitad de la descarga y se vuelve a ejecutar (con el mismo u otro rango que lo incluya), el resultado es el mismo que sin cortes y no hay duplicados. |
| FR-012 | AC-012 | [`raw-requirement.md`](references/raw-requirement.md) | Ninguna | Demostración | La consola muestra el paso en curso, el contador descargados/total y, al final, los totales por estado, los faltantes y las rutas. |
| FR-013 | AC-013 | [`raw-requirement.md`](references/raw-requirement.md) | Ninguna | Prueba | La bitácora cumple `observability/CR-001` a `CR-006` del [estándar de observabilidad](../../../../standards/observability.md). |
| FR-014 | AC-014 | [`raw-requirement.md`](references/raw-requirement.md) | FR-005 | Prueba | Una clave con estado distinto de `AUTORIZADO` queda en `NO_AUTORIZADO` con el estado del SRI, aparece en Resumen y No descargados, y no tiene fila en Comprobantes ni PDF. |
| NFR-001 | AC-015 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-005 | Análisis | Según los tiempos de la bitácora, el promedio de 3 corridas de un mes de ~200 comprobantes, con conexión ≥ 10 Mbps y sin errores del SRI, es menor a 5 minutos sin contar login ni captcha. |
| NFR-002 | AC-016 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-010 | Prueba | Descargados + no autorizados + faltantes = total de claves válidas del listado (100 %). |
| NFR-003 | AC-017 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-005 | Prueba | Con fallos simulados (tiempo agotado, 5xx, 429), cada clave se reintenta como máximo 6 veces con esperas de 1–32 s y termina `FALTANTE`/`RED_AGOTADA`; otras respuestas no se reintentan; nunca hay más de 5 consultas simultáneas. |
| NFR-004 | AC-018 | [`raw-requirement.md`](references/raw-requirement.md) | FR-001 | Prueba | Tras una ejecución con una clave de prueba conocida, buscarla en `<destino>`, la bitácora, la base local y el perfil del navegador da 0 apariciones. |
| NFR-005 | AC-019 | [`raw-requirement.md`](references/raw-requirement.md) | Ninguna | Demostración | El ejecutable completa una descarga en un Windows 10 y en un Windows 11 sin Python instalado. |
| NFR-006 | AC-020 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | Ninguna | Inspección | `security/CR-004` termina en `PASS` en `scripts\arch\verify.py` (todas las URLs y selectores del portal en un único archivo). |
| FR-015 | AC-021 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-009 | Prueba | Con el Excel del mes abierto (bloqueado), se crea `comprobantes_<identificación>_<AAAA-MM>_<HHMMSS>.xlsx` y la consola informa su ruta. |
| FR-016 | AC-022 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-005, FR-006 | Prueba | Con XML válidos ya presentes en `xml\` y no registrados, se registran sin consultar el web service; un XML corrupto se vuelve a descargar. |
| FR-017 | AC-023 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-011 | Prueba | Ante Ctrl+C o un error de escritura simulado, las claves ya descargadas quedan en `DESCARGADO`, el navegador se cierra y la bitácora registra el fin `INTERRUMPIDO` o `FALLIDO`. |
| FR-018 | AC-024 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | FR-002 | Demostración | Con una clave incorrecta, el sistema hace un solo intento de inicio de sesión, informa el rechazo en español y termina como `FALLIDO`. |
| FR-019 | AC-026 | [`raw-requirement-03`](references/raw-requirement-03-segunda-validacion.md) | FR-010, FR-017 | Prueba | En escenarios simulados de cada resultado (todo descargado; con faltantes; inicio de sesión rechazado; Ctrl+C), la consola y la bitácora muestran `COMPLETADO`, `COMPLETADO_CON_FALTANTES`, `FALLIDO` e `INTERRUMPIDO`, y el proceso termina con 0, 1, 2 y 130 respectivamente. |
| FR-013 | AC-025 | [`raw-requirement-02`](references/raw-requirement-02-validacion-externa.md) | Ninguna | Inspección | `observability/CR-007` termina en `PASS` en `scripts\arch\verify.py` (sin `print()` fuera de la interfaz de consola). |

## 13. Riesgos

| ID | Riesgo | Probabilidad | Impacto | Mitigación | Relacionado con |
| -- | ------ | -------------- | ------- | ----------- | ------------------ |
| R-01 | El SRI cambia el portal (URLs, selectores, flujo) | Alta | Alto | Selectores en un solo archivo; prueba periódica contra el portal real | FR-002, FR-003, NFR-006 |
| R-02 | El web service limita la antigüedad de los comprobantes consultables | Media | Alto | Confirmar en LAB-001 con claves reales y decidir la vía de respaldo | FR-005, NFR-002 |
| R-03 | El captcha se vuelve más frecuente o agresivo | Media | Medio | Lo resuelve el contador; sesión persistente por cliente | FR-002 |
| R-04 | El SRI está lento o caído en fechas de declaración | Alta | Medio | Reintentos con espera creciente y reanudación por clave | NFR-003, FR-011 |
| R-05 | La sesión de cada cliente queda guardada en el PC del contador | Media | Medio | Perfil en `%LOCALAPPDATA%`; opción para borrar la sesión diferida (2.6) | FR-002 |
| R-06 | El RIDE generado difiere del oficial | Baja | Medio | Lista de chequeo por tipo comparada con RIDE oficiales | FR-008 |
| R-07 | El antivirus o SmartScreen bloquea el ejecutable | Media | Medio | Documentar cómo permitirlo; firma de código opcional (de pago) a futuro | NFR-005 |
| R-08 | El filtro del portal no es por mes de emisión (p. ej. por autorización) | Media | Bajo | Cada clave se cuenta en su mes de emisión según la propia clave (BR-04), así el Resumen cuadra con cualquier filtro; confirmar el filtro en un laboratorio del portal | FR-003, BR-04 |

## 14. Enlaces y archivos de apoyo

- **Requerimiento original:** [`references/raw-requirement.md`](references/raw-requirement.md)
- **Resolución de la validación externa:** [`references/raw-requirement-02-validacion-externa.md`](references/raw-requirement-02-validacion-externa.md) · [segunda validación](references/raw-requirement-03-segunda-validacion.md)
- **Laboratorio del web service:** [LAB-001](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md)
- **Propuestas:** [propuesta de negocio](../../../../propuestas/propuesta-descarga-facturas-sri.md) · [arquitectura de la solución](../../../../propuestas/arquitectura-solucion.md)

## 15. Historias de usuario derivadas

| US-XXX | Título | FR-XXX cubiertos |
| ------ | ------ | ----------------- |

## Observaciones

- **Decisión pendiente (bloquea Ready):** qué hacer si el web service no entrega el XML de una clave
  (posible límite de antigüedad, R-02): bajarlo desde el portal o dejarlo `FALTANTE` con motivo
  `FUERA_DE_RANGO`. Se decide tras ejecutar
  [LAB-001](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md) con claves reales
  de distintas antigüedades.
- Las decisiones de openpyxl, ReportLab + python-barcode y PyInstaller se registrarán como ADR al implementarse.
- El modelo detallado de la base local se documenta con `/design-define` antes de implementar FR-007.

## Validación

### Definition of Ready (DoR)

| Criterio DoR | Estado | Notas |
| ------------ | ------ | ----- |
| Stack tecnológico resuelto | Met | Decidido por el usuario; ADR-001 a ADR-005 más tres piezas estándar. |
| Repositorios y proyecto base definidos | Met | App-Contable, existente. |
| Objetivos y métricas de éxito definidos | Met | OB-01 y OB-02. |
| Requisitos funcionales completos y priorizados | Met | FR-001 a FR-019, aprobados. |
| Requisitos no funcionales revisados, priorizados y con umbral | Met | NFR-001 a NFR-006 con umbral y condiciones de medición. |
| Interfaces externas revisadas | Met | Consola, portal SRI, web service, Edge, HTTPS. |
| Requisitos de datos formalizados | Met | Sección 9 y 9.1. |
| Cumplimiento normativo trazado | Met | LOPDP, ficha técnica del SRI, términos del portal. |
| Diseño de interfaz revisado | N/A | Consola; sin UI gráfica en esta versión. |
| Criterios de aceptación (AC-XXX) completos | Met | AC-001 a AC-026. |
| Método de verificación asignado | Met | Todos los AC con método. |
| Riesgos identificados | Met | R-01 a R-08. |
| Alcance y fuera de alcance claros | Met | Sección 1.2. |
| Sin aclaraciones pendientes | Not Met | Vía de respaldo para XML no disponibles en el web service (LAB-001). |
| Validación final (Ola 3) superada | Partial | Dos validaciones externas sin hallazgos graves; la segunda dejó 10 puntos medios/bajos, ya resueltos. Falta cerrar la decisión pendiente. |
