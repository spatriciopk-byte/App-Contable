# Capability: API de descargas

**Fecha de creación:** 2026-11-16
**Última actualización:** 2026-11-27

## Propósito

Contrato de la API HTTP local (`http://127.0.0.1:8765` por defecto) con la que una aplicación consumidora o Postman
crea, consulta, cancela y reintenta trabajos de descarga de comprobantes recibidos del SRI (también a partir de un listado `.txt` del SRI
ya descargado, según [US-015](../../specs/changes/user-stories/US-015-descarga-desde-listado-subido/README.md)), y configuración de arranque
del servidor (puerto, carpeta de destino y carpeta de logs), según
[SRS-001](../../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md),
[US-002](../../specs/changes/user-stories/US-002-crear-consultar-trabajos-descarga/README.md),
[ADR-006](../../adr/ADR-006-api-http-local-fastapi.md) y los [estándares de API](../../standards/api.md). Fuera de
alcance: la lógica de descarga por clave (portal, web service, base local, RIDE, Excel), que se documentará en su
propia capability.

## Lista blanca de acceso

Un archivo versionado y editable por ambiente (`config/allowlist.dev.toml`, `config/allowlist.qa.toml` y
`config/allowlist.prod.toml`)
([ADR-011](../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md)), que cada `.env.<ambiente>` elige con
`SRI_DESCARGAS_ALLOWLIST_FILE`, controla tres cosas; todo lo que no figure en él se bloquea y los cambios se
aplican al reiniciar el motor:

| Sección | Efecto en la API |
| ------- | ---------------- |
| `[cors] allowed_origins` | La API responde con cabeceras CORS solo a estos orígenes (coincidencia exacta de esquema, host y puerto); lista vacía = ninguno; nunca `*` |
| `[inbound] allowed_hosts` | Una petición con otro `Host` recibe `400` `HOST_NOT_ALLOWED` ([MD-006](models/MD-006-error-api.md)) antes de autenticar; el host de escucha `SRI_DESCARGAS_HOST` también debe figurar aquí |
| `[outbound] allowed_domains` | El motor solo se conecta a estos dominios; el cliente `httpx` guardado bloquea y registra cualquier otro, incluidas las redirecciones |

Un archivo ausente o inválido (TOML mal formado, claves ausentes, entradas vacías o `*`) termina el arranque con código 1
y un mensaje en español que nombra la sección y la clave. La ruta se cambia con `SRI_DESCARGAS_ALLOWLIST_FILE`.

## Modelos de datos

| Id | Modelo | Descripción |
| -- | ------ | ----------- |
| [MD-001](models/MD-001-solicitud-descarga.md) | Solicitud de descarga | Cuerpo de `POST /v1/downloads`: identificación, clave del SRI, rango de fechas `date_from`/`date_to` con recorte al día actual, tipos obligatorios y `download_mode`; carpetas de salida y logs fuera de la solicitud |
| [MD-002](models/MD-002-trabajo-descarga.md) | Trabajo de descarga | Trabajo en memoria y su representación en las respuestas: estado, outcome, rango pedido y efectivo, modo, hora de inicio, progreso, resumen y error |
| [MD-003](models/MD-003-progreso-trabajo.md) | Progreso del trabajo | Paso, mes y día en proceso, descargados / total / faltantes, porcentaje, tiempo transcurrido y estimado restante |
| [MD-004](models/MD-004-resumen-trabajo.md) | Resumen del trabajo | Totales por estado de clave, claves no descargadas y rutas de salida absolutas |
| [MD-005](models/MD-005-clave-no-descargada.md) | Clave no descargada | Clave que no llegó a `DESCARGADO`, con estado, motivo y mensaje del SRI |
| [MD-006](models/MD-006-error-api.md) | Error de la API | Formato `{"error": {"code", "message", "details"?}}`, detalle del trabajo activo en `JOB_IN_PROGRESS` y catálogo de códigos HTTP y de ejecución |

## APIs / Endpoints

| Id | Grupo | Operaciones | Descripción |
| -- | ----- | ----------- | ----------- |
| [API-001](apis/API-001-trabajos-descarga.md) | Trabajos de descarga | `POST /v1/downloads`, `GET /v1/downloads/{job_id}`, `DELETE /v1/downloads/{job_id}`, `POST /v1/downloads/{job_id}/retry` | Ciclo de vida del trabajo, con token Bearer |
| [API-002](apis/API-002-salud-servicio.md) | Salud del servicio | `GET /health` | Servicio vivo y versión, sin token |
| [API-003](apis/API-003-descarga-desde-listado.md) | Descarga desde listado subido | `POST /v1/downloads/from-listing` | Crea un trabajo `LISTING` a partir del listado `.txt` del SRI subido por `multipart/form-data`, sin portal ni clave del SRI, con token Bearer; se consulta y cancela con API-001 |

## Flujos / Procesos

| Id | Flujo | Descripción |
| -- | ----- | ----------- |
| [FL-001](flows/FL-001-ciclo-vida-trabajo.md) | Ciclo de vida del trabajo de descarga | Arranque del servidor con sus carpetas, creación con recorte al día actual, un trabajo a la vez con `409` informativo, recorrido mes a mes y día a día, modos de descarga, captcha, cancelación, reintento de `FALTANTE`, descarga desde un listado subido (caso de uso compartido `DownloadFromListing`) y errores de ejecución |

## Diagramas

| Id | Diagrama | Tipo | Alcance |
| -- | -------- | ---- | ------- |
| [DG-001](diagrams/DG-001-estados-trabajo.md) | Estados del trabajo de descarga | Estados | Valores de `status` y eventos de cada transición |
| [DG-002](diagrams/DG-002-componentes-api.md) | Componentes de la API local | Componentes (C4) | Configuración de arranque, API, `TokenValidator`, registro de trabajos y casos de uso en la arquitectura hexagonal |

## Observaciones

**Decidido por el usuario (2026-11-16)** y ya reflejado en el contrato: período con `date_from`/`date_to`
(`YYYY-MM-DD`), recorte de `date_to` al día actual y rechazo de meses futuros; `voucher_types` obligatorio sin valor por
defecto; parámetro `download_mode` (`PENDING` por defecto, `FAILED_ONLY`, `ALL`) con el límite de 12 meses por trabajo;
`<destino>` y logs configurados al arrancar el servidor (sin `output_dir` en la API; si no se pueden crear o escribir,
el servidor no arranca); puerto por defecto `8765`, configurable; `error.details` opcional con el avance del trabajo
activo en `JOB_IN_PROGRESS`; `ROUTE_NOT_FOUND` (404) y `METHOD_NOT_ALLOWED` (405) en el catálogo; `INTERNAL_ERROR` también
como error de ejecución; rutas de salida del resumen absolutas con la identificación completa (excepción del estándar
[`api/sin-secretos-en-logs`](../../standards/api.md)).

**Pendientes de confirmación del usuario** (propuestas de design-define; no se pudo preguntar durante la redacción):

- **[MD-001](models/MD-001-solicitud-descarga.md) — cómputo de los 12 meses:** se propone contar meses calendario entre el mes de `date_from` y el de `date_to`, inclusive (`2025-11-15` a `2026-11-14` abarca 13 y se rechaza). Alternativa: 12 meses corridos desde `date_from` (`date_to` < `date_from` + 12 meses).
- **[MD-001](models/MD-001-solicitud-descarga.md) / [FL-001](flows/FL-001-ciclo-vida-trabajo.md#arranque-del-servidor) — nombres de la configuración de arranque:** faltan los nombres de las variables de entorno y argumentos del puerto, `<destino>` y la carpeta de logs, y cuál prevalece si llegan ambos. Se fijan al planificar.
- **[MD-001](models/MD-001-solicitud-descarga.md):** nombres de campos `identification`, `sri_password`, `date_from`, `date_to`, `voucher_types`, `download_mode`; los campos desconocidos se rechazan con `422`; «hoy» se calcula con la fecha y zona horaria local del equipo al recibir la petición; `download_mode` distingue mayúsculas (`pending` → `422`).
- **[MD-002](models/MD-002-trabajo-descarga.md):** campos adicionales a los del SRS (`kind`, `retry_of`, `date_from`, `date_to`, `effective_date_from`, `effective_date_to`, `download_mode`, `created_at`, `started_at`, `finished_at`); `job_id` en UUID v4. En un `RETRY`, `download_mode` se copia del original solo como dato informativo (el reintento consulta siempre las `FALTANTE` del original). No se define cuánto tiempo se conservan en memoria los trabajos terminados (se asume: hasta reiniciar el servidor, supuesto del SRS-001) ni si el trabajo expone el id de ejecución de 8 caracteres hexadecimales de la bitácora para correlacionar ([glosario](../../glossary.md)).
- **[API-001](apis/API-001-trabajos-descarga.md#post-downloads):** el `202` devuelve, además de `job_id` y `status`, `effective_date_from` y `effective_date_to`, para informar el rango efectivo en la misma respuesta (AC-014 de US-002).
- **[MD-003](models/MD-003-progreso-trabajo.md):** valores de `progress.step` (`WAITING`, `LOGGING_IN`, `FETCHING_LISTINGS`, `DOWNLOADING_XML`, `GENERATING_OUTPUTS`, `FINISHED`); `remaining` descuenta las claves con cualquier estado final (no solo `DESCARGADO`); `percentage` en entero truncado, `0` mientras no se conoce `total` (el porcentaje no refleja el avance de los listados); `elapsed_seconds` incluye la espera del captcha.
- **[MD-003](models/MD-003-progreso-trabajo.md#cálculo-de-la-estimación) — estimación:** ritmo de claves por segundo del propio trabajo desde que entra en `DOWNLOADING_XML`, con un mínimo de 5 claves procesadas antes de estimar; `null` en `GENERATING_OUTPUTS` y antes de conocer `total`. El umbral y la exclusión de la generación de RIDE y Excel son propuestas.
- **[MD-003](models/MD-003-progreso-trabajo.md) / [FL-001](flows/FL-001-ciclo-vida-trabajo.md) — recorrido día a día:** el contrato asume que primero se obtienen todos los listados (día a día) y después se consultan las claves en orden de fecha de emisión. Si LAB-002 muestra que conviene alternar listado y descarga por día, `total` crecería durante el trabajo y habría que revisar `total`, `percentage` y la estimación.
- **[MD-006](models/MD-006-error-api.md):** forma `details.active_job` con los campos pedidos; no incluye `kind`, `download_mode` ni el rango efectivo del trabajo activo (se pueden añadir si el consumidor los necesita). Sin `details` en los demás códigos (p. ej. `422` no lista los campos inválidos).
- **[MD-004](models/MD-004-resumen-trabajo.md) / [MD-005](models/MD-005-clave-no-descargada.md):** traducción a inglés de estados y motivos de clave para la API (`DOWNLOADED`/`NOT_AUTHORIZED`/`MISSING`/`INVALID`; `NOT_FOUND`/`RETRIES_EXHAUSTED`/`DATE_OUT_OF_RANGE`/`INVALID_XML`), según «los campos y códigos de la API van en inglés» (sección 2.3 del SRS-001); el Excel y la bitácora conservan los términos en español. El resumen agrega todos los meses sin desglose por tipo.
- **[API-001](apis/API-001-trabajos-descarga.md):** `DELETE` responde `200` solo cuando el trabajo ya se detuvo (puede tardar unos segundos en cerrar el navegador); orden de comprobación token → `404` → `422` → `409`; el reintento se permite sobre cualquier trabajo terminado (`COMPLETED`, `FAILED` o `CANCELLED`) con `summary.totals.missing > 0` y consulta las claves `FALTANTE` de ese trabajo (propuestas por confirmar al planificar, según US-003).
- **[API-002](apis/API-002-salud-servicio.md):** cuerpo `{ "status": "ok", "version" }` con la versión de `sri_descargas.__version__`.
- **[DG-002](diagrams/DG-002-componentes-api.md):** la capa del «Registro de trabajos» y de la «Configuración de arranque», y los nombres de los casos de uso, se deciden al planificar las tareas.
- **[API-003](apis/API-003-descarga-desde-listado.md) — decisiones de US-015 (2026-11-27), confirmadas al implementar:**
  - **Códigos de error nuevos** (ya existen en `ErrorCode`): `413` `LISTING_TOO_LARGE`; `422` `INVALID_LISTING_FILE` (archivo vacío o sin las 12 columnas, sin claves válidas, más de una `IDENTIFICACION_RECEPTOR`, receptor vacío o inválido); `422` `LISTING_IDENTIFICATION_MISMATCH` (`identification` ≠ receptor). Los errores de los campos del formulario siguen en `INVALID_PARAMETERS`. Alternativa: un único `INVALID_LISTING_FILE` también para la discrepancia de `identification`. Registrados en [MD-006](models/MD-006-error-api.md) como propuestos.
  - **Valor nuevo de `kind`:** `LISTING` ([MD-002](models/MD-002-trabajo-descarga.md)), para distinguir el trabajo creado desde un listado (ya existe en `JobKind`).
  - **Período y tipos del trabajo:** `date_from`/`effective_date_from` = fecha de emisión más antigua de las claves válidas y `date_to`/`effective_date_to` = la más reciente, sin recorte al día actual; `voucher_types` = tipos presentes en las claves. No se aplica el límite de 12 meses de [MD-001](models/MD-001-solicitud-descarga.md) (la historia no lo exige).
  - **«Sin ninguna clave»:** se interpreta como «sin ninguna clave válida» (un archivo solo con claves inválidas → `422`, porque no habría período ni nada que descargar). Alternativa: aceptarlo y terminar `COMPLETED` con todas `INVÁLIDA`.
  - **Receptor:** se exige cédula o RUC válido (mismo dígito verificador que [MD-001](models/MD-001-solicitud-descarga.md)) y ninguna fila con clave y receptor vacío; la comparación con `identification` es exacta tras recortar espacios. `listing_recipients` lee `IDENTIFICACION_RECEPTOR` con la misma validación del encabezado que `parse_listing`, sin cambiar su resultado para el listado del portal.
  - **Legibilidad:** Latin-1 decodifica cualquier secuencia de bytes, así que «no legible» se reduce a archivo vacío o sin el encabezado esperado; no se distingue un archivo binario.
  - **Límite de tamaño:** 5 MB = 5 242 880 bytes (MiB), configurable por entorno ([ADR-010](../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md)); la variable es `SRI_DESCARGAS_LISTING_MAX_BYTES`. El `413` se evalúa por el `Content-Length` del cuerpo (con un margen de 64 KiB para el sobre multipart) y por el tamaño real del archivo.
  - **Orden de comprobación:** token → `413` (la comprobación anticipada por `Content-Length` solo exige que la petición traiga `Authorization`) → `INVALID_PARAMETERS` → `INVALID_LISTING_FILE` → `LISTING_IDENTIFICATION_MISMATCH` → `409`. Un `Content-Type` distinto de `multipart/form-data` se responde `422` `INVALID_PARAMETERS` (no `415`), para no ampliar el catálogo HTTP.
  - **Bitácora:** el inicio de un trabajo `LISTING` registra la identificación parcialmente oculta y los conteos del listado (filas, válidas, inválidas, repetidas), nunca su contenido; la bitácora del trabajo registra los pasos `descarga-xml` y `conciliacion` solo con conteos, según el estándar de [observabilidad](../../standards/observability.md).
  - **`error.details` en `INVALID_LISTING_FILE`:** no se usa (el motivo va en `message`, como en el resto de códigos distintos de `JOB_IN_PROGRESS`); si el consumidor necesita un motivo estructurado, se propondría `details.reason` (`MISSING_COLUMNS`, `NO_VALID_KEYS`, `MULTIPLE_RECIPIENTS`, `INVALID_RECIPIENT`).
- El SRS-001 está en `Draft` (pendiente LAB-002); un cambio en sus FR-001, FR-003, FR-012, FR-021 a FR-026 o BR-03 obliga a revisar esta capability.
