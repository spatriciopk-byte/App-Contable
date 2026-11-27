# Manual de uso de la API del motor de descargas SRI

Guía para quien integra o prueba el motor `sri_descargas` (otra aplicación, un desarrollador o Postman). Explica para
qué sirve cada endpoint, qué datos recibe, qué tipos tienen, qué responde y qué errores puede devolver. Se mantiene
actualizado junto con cada endpoint nuevo o modificado
([ADR-009](../adr/ADR-009-documentacion-de-la-api.md), [estándar de API](../standards/api.md)).

Para el diseño y las decisiones detrás de la API, ver el contrato técnico en
[`docs/architecture/api-descargas/`](../architecture/api-descargas/README.md) y el
[ADR-006](../adr/ADR-006-api-http-local-fastapi.md).

## 1. Qué es y para qué sirve

El motor descarga los **comprobantes electrónicos recibidos** de un cliente desde el SRI de Ecuador para un período
dado. La API local permite que otra aplicación pida esa descarga, siga su avance y reciba el resultado, sin
interfaz propia.

- La descarga tarda minutos y puede esperar a que una persona resuelva un captcha en la ventana de Edge. Por eso
  funciona con **trabajos**: se crea un trabajo, se recibe un `job_id` y se consulta su estado hasta que termina.
- Solo hay **un trabajo activo a la vez** y un solo cliente por trabajo.
- Las credenciales del SRI se envían en cada trabajo, se usan solo en el equipo y nunca se guardan ni se devuelven.

## 2. Disponibilidad por historia

La API se construye por historias de usuario; cada endpoint aparece en este manual con el estado de su implementación.

| Endpoint | Historia | Estado |
|---|---|---|
| `GET /health` | [US-001](../specs/changes/user-stories/US-001-api-local-token-errores/README.md) | Disponible |
| `POST /v1/downloads` | [US-002](../specs/changes/user-stories/US-002-crear-consultar-trabajos-descarga/README.md) | Disponible |
| `GET /v1/downloads/{job_id}` | [US-002](../specs/changes/user-stories/US-002-crear-consultar-trabajos-descarga/README.md) | Disponible |
| `DELETE /v1/downloads/{job_id}` | [US-003](../specs/changes/user-stories/US-003-cancelar-reintentar-trabajos/README.md) | Disponible |
| `POST /v1/downloads/{job_id}/retry` | [US-003](../specs/changes/user-stories/US-003-cancelar-reintentar-trabajos/README.md) | Disponible |
| `POST /v1/downloads/from-listing` | [US-015](../specs/changes/user-stories/US-015-descarga-desde-listado-subido/README.md) | Disponible |

Al implementar cada historia se cambia su estado a `Disponible` y se agregan los ejemplos verificados.

> **Ejecutor real y ejecutor simulado.** Los trabajos los ejecuta el ejecutor que elige la configuración
> (`SRI_DESCARGAS_RUNNER`, sección 3), sin cambiar los endpoints:
>
> - **`real`:** abre Microsoft Edge con un **perfil nuevo en cada trabajo** (borra el anterior al empezar y el actual
>   al terminar), inicia sesión en SRI en Línea (siempre, porque no se conserva sesión; hace **un solo intento** de
>   inicio de sesión) y, si aparece un captcha, el trabajo pasa a
>   `AWAITING_CAPTCHA` hasta 5 minutos para que **una persona lo resuelva en la ventana de Edge**. Obtiene el listado
>   de cada mes y tipo, (o de cada día, si el rango del mes es parcial; «Todos» si cubre el mes entero o termina hoy),
>   y si el SRI responde «Captcha incorrecta» espera (20, 40, 80, 160 y 300 s), vuelve a iniciar sesión con un perfil
>   nuevo y repite la misma consulta, sin perder lo ya obtenido; si agota las esperas, el trabajo falla con ese aviso; cierra el navegador y descarga el XML autorizado de cada clave del web service público del SRI
>   (reintentos de 1 a 32 s, hasta 5 consultas simultáneas), guardándolo en
>   `<destino>\<identificación>\<AAAA-MM>\xml\<clave>.xml` según el mes de emisión de la clave. Hoy solo está
>   habilitada la **factura (`01`)**; el resumen del trabajo (`summary`) trae los totales, los no descargados con su
>   motivo y mensaje del SRI y la carpeta de cada mes. Repetir un cliente reanuda por clave según `download_mode`.
> - **`simulado`:** recorre los pasos y el avance con 20 claves ficticias, sin abrir el navegador ni consultar al SRI, y
>   no escribe archivos de comprobantes. Sirve para probar la API (por ejemplo desde Postman).
>
> Con el ejecutor real, `POST /v1/downloads` abre una ventana de Edge en el equipo que ejecuta el servidor. La clave del
> SRI se usa solo para iniciar sesión y se descarta al terminar el trabajo; el perfil de Edge se borra al terminar, así que no
> queda ni la sesión del portal ni la clave. El Excel y el PDF llegan con historias posteriores.

## 3. Arranque y configuración

El servidor se configura al arrancar, no en las peticiones. Ningún valor está escrito en el código: host, puerto y
lista blanca viven en un archivo por ambiente, [`.env.dev`](../../.env.dev), [`.env.qa`](../../.env.qa) o
[`.env.prod`](../../.env.prod) (en la raíz, sin secretos, versionados), que elige la variable `SRI_DESCARGAS_ENV`
(`dev`, `qa` o `prod`), definida en el archivo `ambiente.env` de la raíz o en el entorno del proceso;
no tiene valor por defecto y, si falta, el servidor no arranca. En `dev` el servidor escucha **solo en `127.0.0.1`** (no acepta
conexiones de otros equipos).

| Opción | Variable de entorno | Argumento | Valor |
|---|---|---|---|
| Ambiente | `SRI_DESCARGAS_ENV` | (ninguno) | Obligatorio; en `ambiente.env` o en el entorno: `dev`, `qa` o `prod` |
| Host | `SRI_DESCARGAS_HOST` | (ninguno) | Obligatorio; en `.env.<ambiente>` (hoy `127.0.0.1`) |
| Archivo de lista blanca | `SRI_DESCARGAS_ALLOWLIST_FILE` | (ninguno) | Obligatorio; en `.env.<ambiente>` (`config/allowlist.<ambiente>.toml`) |
| Puerto | `SRI_DESCARGAS_PORT` | `--port` | Obligatorio; en `.env.<ambiente>` (hoy `8765`) |
| Carpeta de destino de los archivos (disponible con [US-002](../specs/changes/user-stories/US-002-crear-consultar-trabajos-descarga/README.md)) | `SRI_DESCARGAS_OUTPUT_DIR` | `--output-dir` | Obligatorio; en `.env.<ambiente>` (hoy `~\Documents\AppContable`, la carpeta Documents del usuario) |
| Carpeta de logs (disponible con US-002) | `SRI_DESCARGAS_LOGS_DIR` | `--logs-dir` | Obligatorio; en `.env.<ambiente>` (hoy `%LOCALAPPDATA%\AppContable\logs`) |
| Carpeta de perfiles de Edge (disponible con [US-008](../specs/changes/user-stories/US-008-ejecutor-real-conciliacion/README.md)) | `SRI_DESCARGAS_PROFILES_DIR` | `--profiles-dir` | Obligatorio; en `.env.<ambiente>` (hoy `%LOCALAPPDATA%\AppContable\perfiles-navegador`); allí se crea el perfil de cada trabajo y se borra al empezar y al terminar; nunca guarda la clave del SRI |
| Tamaño máximo del listado subido (disponible con [US-015](../specs/changes/user-stories/US-015-descarga-desde-listado-subido/README.md)) | `SRI_DESCARGAS_LISTING_MAX_BYTES` | (ninguno) | Obligatorio; en `.env.<ambiente>`, en bytes (hoy `5242880`, 5 MB); un archivo mayor se rechaza con `413` |
| Ejecutor de trabajos (disponible con US-008) | `SRI_DESCARGAS_RUNNER` | (ninguno) | Obligatorio; en `.env.<ambiente>`: `real` (portal y web service del SRI) o `simulado` (hoy `real`) |

**Precedencia:** el argumento (`--port`, `--output-dir`, `--logs-dir` o `--profiles-dir`) prevalece sobre la variable de entorno del proceso, esta sobre un archivo
`.env` local (ignorado por git, para cambios propios de su equipo) y este sobre `.env.<ambiente>`. Un ambiente
desconocido, un archivo `.env.<ambiente>` ausente o una variable obligatoria sin definir impiden el arranque
(código 1, mensaje en español que nombra la variable o el archivo). El puerto debe ser un entero
entre 1 y 65535. El host de escucha debe figurar en `[inbound] allowed_hosts` de la lista blanca (ver abajo); un host vacío
o ausente de la lista se rechaza. Si el host o el puerto son inválidos, el puerto está ocupado, o no se puede crear o
escribir en alguna carpeta, el servidor no arranca, muestra el motivo en español (nombrando la variable) y termina con
código 1. El servidor se detiene con Ctrl+C.

### Lista blanca de acceso

Cada ambiente tiene su archivo de lista blanca, [`config/allowlist.dev.toml`](../../config/allowlist.dev.toml),
[`config/allowlist.qa.toml`](../../config/allowlist.qa.toml) o
[`config/allowlist.prod.toml`](../../config/allowlist.prod.toml) (versionado), con tres listas editables. Todo lo
que no figure en ellas se bloquea. Para agregar o quitar una entrada, edite el archivo y **reinicie el motor** (no hay
recarga en caliente). El valor `*` y las entradas vacías no se admiten; un archivo ausente o inválido impide el
arranque (código 1, mensaje en español que nombra la sección y la clave). La ruta de cada ambiente se define con
`SRI_DESCARGAS_ALLOWLIST_FILE` en su `.env.<ambiente>`. **Si cambia de dominio o quiere que otro sitio se conecte
a la API, agregue su origen completo (por ejemplo `https://app.midominio.com`) a `[cors] allowed_origins` del
ambiente correspondiente.**

| Sección y clave | Qué controla | Por defecto |
|---|---|---|
| `[cors] allowed_origins` | Orígenes web (esquema, host y puerto exactos) que pueden llamar a la API desde un navegador. Lista vacía: ningún origen, y la API no responde con cabeceras CORS | dev: `http://127.0.0.1:3000`; qa y prod: `[]` |
| `[inbound] allowed_hosts` | Valores permitidos de la cabecera `Host` (el puerto no cuenta). Otro `Host` recibe `400` `HOST_NOT_ALLOWED`. El host de escucha `SRI_DESCARGAS_HOST` también debe figurar aquí | `127.0.0.1`, `localhost` |
| `[outbound] allowed_domains` | Dominios exactos a los que el motor puede conectarse; un subdominio debe listarse aparte. Un dominio no listado se bloquea y se registra en el log | `cel.sri.gob.ec`, `srienlinea.sri.gob.ec` |

Ejemplo de `HOST_NOT_ALLOWED`:

```json
{ "error": { "code": "HOST_NOT_ALLOWED", "message": "El host de la petición no está permitido." } }
```

Ejemplo de `.env` (en la carpeta de ejecución; no se versiona):

```ini
SRI_DESCARGAS_HOST=127.0.0.1
SRI_DESCARGAS_PORT=8800
```

Arranque (desde la raíz del repositorio, con el entorno `.venv`):

```powershell
.venv\Scripts\python.exe -m sri_descargas --port 8765
```

Para conocer solo la versión instalada: `.venv\Scripts\python.exe -m sri_descargas --version`.

La documentación interactiva (OpenAPI) está en `http://127.0.0.1:8765/docs` y se puede importar en Postman desde
`http://127.0.0.1:8765/openapi.json`.

## 4. Autenticación

Todos los endpoints, salvo `GET /health`, exigen la cabecera:

```
Authorization: Bearer <token>
```

En esta versión **cualquier token no vacío es válido**. La validación real (expiración, revocación, sesión y permisos)
llegará después, y sus errores ya están definidos en el catálogo de la sección 8. El token nunca se escribe en logs ni
en respuestas.

## 5. Flujo típico

1. `POST /v1/downloads` con los datos del cliente → responde `202` con el `job_id`.
2. `GET /v1/downloads/{job_id}` cada pocos segundos → muestra estado, paso, avance y tiempo estimado.
3. Si el estado es `AWAITING_CAPTCHA`, el contador resuelve el captcha en la ventana de Edge.
4. Cuando el estado es `COMPLETED`, `FAILED` o `CANCELLED`, leer el resumen o el error.
5. Si quedaron claves faltantes: `POST /v1/downloads/{job_id}/retry`.
6. Para detener una descarga en curso: `DELETE /v1/downloads/{job_id}`.

Si ya tiene el listado `.txt` del SRI y el portal no responde, reemplace el paso 1 por `POST /v1/downloads/from-listing`
con ese archivo; los pasos 2 a 6 son iguales.

Para cargar más de 12 meses (por ejemplo, un usuario nuevo), encadenar trabajos, uno a la vez, por ejemplo uno por año
con `download_mode` `ALL`.

## 6. Endpoints

### 6.1 `GET /health` — Estado del servicio

**Para qué sirve:** comprobar que el servidor está en marcha y conocer la versión del motor. No requiere token.

| Respuesta | Cuándo | Cuerpo |
|---|---|---|
| `200` | Siempre que el servidor responda; ignora cualquier cabecera `Authorization` | `{"status": "ok", "version": "0.1.0"}` |

**Body (cuerpo) de la petición:** ninguno. Es un `GET`: no envíe cuerpo ni `Content-Type`.

```bash
curl http://127.0.0.1:8765/health
```

### 6.2 `POST /v1/downloads` — Crear un trabajo de descarga

**Para qué sirve:** pedir la descarga de los comprobantes recibidos de un cliente para un período. Valida los datos
antes de abrir el navegador y crea un trabajo que se ejecuta en segundo plano.

**Cabeceras:** `Authorization: Bearer <token>` y `Content-Type: application/json`.

**Cuerpo (JSON):**

| Campo | Tipo | Obligatorio | Para qué sirve y reglas |
|---|---|---|---|
| `identification` | texto (solo dígitos) | Sí | Cédula (10 dígitos) o RUC (13 dígitos terminados en `001`) del cliente, con dígito verificador válido. |
| `sri_password` | texto | Sí | Clave del cliente en SRI en Línea. Solo se usa en este trabajo; no se guarda ni se devuelve. |
| `date_from` | fecha `AAAA-MM-DD` | Sí | Primer día de emisión (inclusive). No puede ser posterior a hoy ni a `date_to`. |
| `date_to` | fecha `AAAA-MM-DD` | Sí | Último día de emisión (inclusive). Su mes no puede ser futuro. Si cae en el mes actual y es posterior a hoy, se **recorta a hoy**. |
| `voucher_types` | lista de textos | Sí | Tipos de comprobante a descargar. Al menos uno, sin repetir. **No hay valor por defecto.** Ver códigos abajo. |
| `download_mode` | texto | No | Qué claves consulta el trabajo. `PENDING` (por defecto), `FAILED_ONLY` o `ALL`. Ver sección 7. |

Reglas del período: un mes completo, varios meses o algunos días de un mes se piden con el mismo par de fechas, con
un máximo de **12 meses calendario** por trabajo. No se aceptan campos desconocidos (por ejemplo `output_dir`): la
carpeta de destino se configura al arrancar el servidor.

Códigos de `voucher_types`:

| Código | Tipo |
|---|---|
| `01` | Factura |
| `03` | Liquidación de compra |
| `04` | Nota de crédito |
| `05` | Nota de débito |
| `06` | Guía de remisión |
| `07` | Comprobante de retención |

**Ejemplo de body (JSON)** — petición completa, datos ficticios:

```json
{
  "identification": "1790012345001",
  "sri_password": "********",
  "date_from": "2026-01-01",
  "date_to": "2026-11-30",
  "voucher_types": ["01", "04", "07"],
  "download_mode": "PENDING"
}
```

**Ejemplo de body mínimo** — solo los campos obligatorios, un único mes de facturas (`download_mode` toma `PENDING`):

```json
{
  "identification": "1710034065",
  "sri_password": "********",
  "date_from": "2026-03-01",
  "date_to": "2026-03-31",
  "voucher_types": ["01"]
}
```

**Ejemplo de body rechazado** — trae un campo desconocido (`output_dir`), responde `422` `INVALID_PARAMETERS`:

```json
{
  "identification": "1710034065",
  "sri_password": "********",
  "date_from": "2026-03-01",
  "date_to": "2026-03-31",
  "voucher_types": ["01"],
  "output_dir": "C:\\salida"
}
```

**Ejemplo de petición** (mismo body completo, con `curl`):

```bash
curl -X POST http://127.0.0.1:8765/v1/downloads \
  -H "Authorization: Bearer mi-token" -H "Content-Type: application/json" \
  -d '{"identification": "1790012345001", "sri_password": "********",
       "date_from": "2026-01-01", "date_to": "2026-11-30",
       "voucher_types": ["01", "04", "07"], "download_mode": "PENDING"}'
```

**Respuestas:**

| Código | Cuándo | Cuerpo |
|---|---|---|
| `202` | Trabajo creado en `QUEUED`. Cabecera `Location: /v1/downloads/{job_id}` | `{"job_id", "status": "QUEUED", "effective_date_from", "effective_date_to"}` |
| `401` / `403` | Problemas con el token | Error, ver sección 8 |
| `409` | Ya hay un trabajo activo | Error `JOB_IN_PROGRESS` con el avance del trabajo activo en `error.details.active_job` |
| `422` | Datos inválidos | Error `INVALID_PARAMETERS` con el campo y la regla incumplida |
| `500` | Error inesperado | Error `INTERNAL_ERROR` |

```json
{
  "job_id": "3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
  "status": "QUEUED",
  "effective_date_from": "2026-01-01",
  "effective_date_to": "2026-11-16"
}
```

`effective_date_from` y `effective_date_to` son el rango que realmente se procesará (con el recorte a hoy aplicado).

### 6.3 `GET /v1/downloads/{job_id}` — Consultar un trabajo

**Para qué sirve:** ver el estado, el avance y el resultado de un trabajo. Consultarlo periódicamente hasta que
termine.

**Parámetro de ruta:** `job_id` (texto UUID v4), el que devolvió el `POST`.

**Body (cuerpo) de la petición:** ninguno. Es un `GET`: no envíe cuerpo ni `Content-Type`.

**Respuestas:**

| Código | Cuándo | Cuerpo |
|---|---|---|
| `200` | Trabajo encontrado, en cualquier estado (incluido `FAILED`) | El trabajo, ver campos abajo |
| `401` / `403` | Problemas con el token | Error, ver sección 8 |
| `404` | El `job_id` no existe (o se perdió al reiniciar el servidor) | Error `JOB_NOT_FOUND` |

**Campos del trabajo:**

| Campo | Tipo | Significado |
|---|---|---|
| `job_id` | texto UUID | Identificador del trabajo |
| `kind` | texto | `DOWNLOAD` (creado con `POST /v1/downloads`), `RETRY` (creado con `.../retry`) o `LISTING` (creado con `POST /v1/downloads/from-listing`) |
| `retry_of` | texto UUID o `null` | Trabajo cuyas claves faltantes reintenta este trabajo |
| `status` | texto | Estado, ver sección 7 |
| `outcome` | texto o `null` | Solo en `COMPLETED`: `COMPLETED` o `COMPLETED_WITH_MISSING` |
| `date_from`, `date_to` | fecha | Rango pedido |
| `effective_date_from`, `effective_date_to` | fecha | Rango que se procesa (con recorte a hoy) |
| `voucher_types` | lista de textos | Tipos pedidos |
| `download_mode` | texto | Modo usado |
| `created_at`, `started_at`, `finished_at` | fecha y hora ISO 8601 o `null` | Creación, inicio y fin del trabajo |
| `progress` | objeto | Avance, ver abajo |
| `summary` | objeto o `null` | Resumen al terminar, ver abajo |
| `error` | objeto o `null` | Error de ejecución si el estado es `FAILED` |

**Campos de `progress`:**

| Campo | Tipo | Significado |
|---|---|---|
| `step` | texto | `WAITING`, `LOGGING_IN`, `FETCHING_LISTINGS`, `DOWNLOADING_XML`, `GENERATING_OUTPUTS` o `FINISHED` |
| `message` | texto (español) | Descripción del paso para mostrar al usuario |
| `current_month`, `current_day` | texto o `null` | Mes (`AAAA-MM`) y día (`AAAA-MM-DD`) en proceso |
| `downloaded` | entero | Claves descargadas en este trabajo |
| `total` | entero o `null` | Claves que este trabajo debe consultar; `null` hasta conocer los listados |
| `remaining` | entero o `null` | Claves que faltan por procesar |
| `percentage` | entero 0 a 100 | Porcentaje procesado |
| `elapsed_seconds` | entero o `null` | Segundos desde que empezó |
| `estimated_remaining_seconds` | entero o `null` | Segundos estimados para terminar; `null` hasta tener datos suficientes |

**Campos de `summary` (cuando el trabajo terminó):**

| Campo | Tipo | Significado |
|---|---|---|
| `totals.listed` | entero | Claves distintas en los listados |
| `totals.invalid` | entero | Claves inválidas (no se consultan) |
| `totals.valid` | entero | Claves válidas |
| `totals.downloaded` | entero | Claves descargadas |
| `totals.not_authorized` | entero | Claves que el SRI no autorizó |
| `totals.missing` | entero | Claves que no se pudieron obtener (se pueden reintentar) |
| `totals.outside_requested_period` | entero | Claves emitidas fuera del rango pedido (también contadas en su estado) |
| `not_downloaded` | lista | Una entrada por clave sin descargar: `access_key`, `voucher_type`, `issue_date`, `status` (`NOT_AUTHORIZED`, `MISSING` o `INVALID`), `reason`, `sri_message` y `attempts` |
| `outputs` | lista | Una entrada por mes: `month`, `directory` (ruta absoluta) y `excel_file` (ruta o `null`) |

Ejemplo de trabajo en curso:

```json
{
  "job_id": "3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
  "kind": "DOWNLOAD",
  "status": "RUNNING",
  "date_from": "2026-01-01",
  "date_to": "2026-11-30",
  "effective_date_from": "2026-01-01",
  "effective_date_to": "2026-11-16",
  "voucher_types": ["01", "04", "07"],
  "download_mode": "PENDING",
  "progress": {
    "step": "DOWNLOADING_XML",
    "message": "Descargando XML de 2026-03",
    "current_month": "2026-03",
    "current_day": "2026-03-14",
    "downloaded": 87,
    "total": 412,
    "remaining": 322,
    "percentage": 21,
    "elapsed_seconds": 214,
    "estimated_remaining_seconds": 515
  },
  "summary": null,
  "error": null
}
```

(Se omiten algunos campos por brevedad; la respuesta real los incluye todos.)

Ejemplo del campo `error` de un trabajo `FAILED`:

```json
{ "code": "CAPTCHA_TIMEOUT", "message": "No se resolvió el captcha en 5 minutos. Vuelva a crear la descarga cuando pueda atender la ventana de Edge." }
```

### 6.4 `DELETE /v1/downloads/{job_id}` — Cancelar un trabajo

**Para qué sirve:** detener una descarga en curso. Conserva lo ya procesado, cierra el navegador y deja el trabajo en
`CANCELLED`.

**Body (cuerpo) de la petición:** ninguno. Solo la cabecera `Authorization` y el `job_id` en la ruta; no envíe cuerpo ni `Content-Type`.

| Código | Cuándo | Cuerpo |
|---|---|---|
| `200` | Trabajo cancelado y ya detenido | El trabajo con `status = CANCELLED` |
| `401` / `403` | Problemas con el token | Error, ver sección 8 |
| `404` | El `job_id` no existe | Error `JOB_NOT_FOUND` |
| `409` | El trabajo ya terminó (`COMPLETED`, `FAILED` o `CANCELLED`) | Error `JOB_ALREADY_FINISHED` |

**Ejemplo de petición:**

```bash
curl -X DELETE http://127.0.0.1:8765/v1/downloads/3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34   -H "Authorization: Bearer mi-token"
```

La respuesta `200` tiene la misma forma que la de la sección 6.3, con `status` en `CANCELLED` y `summary` con lo
que se alcanzó a procesar. Responde cuando el trabajo ya se detuvo. Si el trabajo ya había terminado (`409`
`JOB_ALREADY_FINISHED`) no hay nada que cancelar: consúltelo con `GET`.

También se cancela el trabajo activo cuando se detiene el servidor; queda en `CANCELLED` y se registra como
interrumpido en la bitácora.

### 6.5 `POST /v1/downloads/{job_id}/retry` — Reintentar claves faltantes

**Para qué sirve:** volver a consultar solo las claves que quedaron `FALTANTE` en un trabajo terminado. Crea un
trabajo nuevo; **no pide la clave del SRI** ni abre el portal, porque solo consulta el web service público.

**Body (cuerpo) de la petición:** ninguno. Solo la cabecera `Authorization` y el `job_id` del trabajo terminado en la ruta; no envíe cuerpo ni `Content-Type`.

| Código | Cuándo | Cuerpo |
|---|---|---|
| `202` | Trabajo de reintento creado. Cabecera `Location` con el nuevo `job_id` | `{"job_id" (nuevo), "status": "QUEUED", "effective_date_from", "effective_date_to"}` |
| `401` / `403` | Problemas con el token | Error, ver sección 8 |
| `404` | El `job_id` no existe | Error `JOB_NOT_FOUND` |
| `409` | Hay un trabajo activo | Error `JOB_IN_PROGRESS` con su avance |
| `409` | El trabajo no tiene claves faltantes | Error `JOB_NOT_RETRYABLE` |

**Ejemplo de petición:**

```bash
curl -X POST http://127.0.0.1:8765/v1/downloads/3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34/retry   -H "Authorization: Bearer mi-token"
```

```json
{
  "job_id": "9b7e4a10-2c3d-4f5e-8a6b-1c2d3e4f5a6b",
  "status": "QUEUED",
  "effective_date_from": "2026-01-01",
  "effective_date_to": "2026-11-16"
}
```

El trabajo nuevo tiene `kind = RETRY`, `retry_of` con el `job_id` original y `download_mode = FAILED_ONLY`; hereda el
rango y los tipos del original y consulta solo sus claves `FALTANTE` (las `DESCARGADO`, `NO_AUTORIZADO` o
`INVÁLIDA` no se vuelven a consultar). El original no cambia. Si el trabajo indicado aún no terminó, o hay otro
trabajo activo, responde `409` `JOB_IN_PROGRESS`.

### 6.6 `POST /v1/downloads/from-listing` — Crear un trabajo desde un listado del SRI

**Para qué sirve:** descargar los XML de los comprobantes cuando ya tiene el listado `.txt` que entrega el SRI y no
puede o no quiere usar el portal (por ejemplo, porque SRI en Línea no funciona). Usted sube el mismo archivo que baja
del SRI, sin cambiarle la estructura, y el motor obtiene cada XML del web service **sin abrir el navegador ni pedir la
clave del SRI**. El período y los tipos de comprobante salen de las propias claves del archivo.

**Cabeceras:** `Authorization: Bearer <token>` y `Content-Type: multipart/form-data` (lo pone su cliente HTTP).

**Cuerpo (formulario):**

| Campo | Tipo | Obligatorio | Para qué sirve y reglas |
|---|---|---|---|
| `file` | archivo | Sí | El listado `.txt` del SRI: texto separado por tabulaciones, en Latin-1, con el encabezado de 12 columnas (`RUC_EMISOR`, `RAZON_SOCIAL_EMISOR`, `TIPO_COMPROBANTE`, `SERIE_COMPROBANTE`, `CLAVE_ACCESO`, `FECHA_AUTORIZACION`, `FECHA_EMISION`, `IDENTIFICACION_RECEPTOR`, `VALOR_SIN_IMPUESTOS`, `IVA`, `IMPORTE_TOTAL`, `NUMERO_DOCUMENTO_MODIFICADO`). Puede mezclar meses y tipos. Tamaño máximo configurable (`SRI_DESCARGAS_LISTING_MAX_BYTES`, hoy 5 MB). No se guarda. |
| `download_mode` | texto | No | Qué claves consulta el trabajo: `PENDING` (por defecto), `FAILED_ONLY` o `ALL`. Ver sección 7. |
| `identification` | texto (solo dígitos) | No | Cédula o RUC con dígito verificador válido; los espacios alrededor se ignoran. Si se envía, debe ser la del receptor del archivo. |

El cliente se toma de la columna `IDENTIFICACION_RECEPTOR`: todas las filas con clave deben tener el mismo receptor. No se
aceptan otros campos (por ejemplo `sri_password` o `date_from`); una parte del formulario sin nombre (por ejemplo, una fila
vacía marcada en Postman) se ignora.

**Ejemplo de body** (`multipart/form-data`, datos ficticios). No es JSON: son tres partes del formulario. Su cliente HTTP
arma la frontera (`boundary`) y las cabeceras de cada parte; esto es lo que viaja:

```http
POST /v1/downloads/from-listing HTTP/1.1
Host: 127.0.0.1:8765
Authorization: Bearer mi-token
Content-Type: multipart/form-data; boundary=----frontera

------frontera
Content-Disposition: form-data; name="file"; filename="listado-recibidos.txt"
Content-Type: text/plain

RUC_EMISOR	RAZON_SOCIAL_EMISOR	TIPO_COMPROBANTE	SERIE_COMPROBANTE	CLAVE_ACCESO	FECHA_AUTORIZACION	FECHA_EMISION	IDENTIFICACION_RECEPTOR	VALOR_SIN_IMPUESTOS	IVA	IMPORTE_TOTAL	NUMERO_DOCUMENTO_MODIFICADO
9999999999001	COMERCIAL EJEMPLO S.A.	Factura	001-001-000000101	0510202601999999999900110010010000001011234567810	2026-10-05 10:00:00	05/10/2026	1710034065	10.00	1.20	11.20	
9999999999001	COMERCIAL EJEMPLO S.A.	Factura	001-001-000000102	1810202601999999999900110010010000001021234567813	2026-10-18 10:00:00	18/10/2026	1710034065	10.00	1.20	11.20	
------frontera
Content-Disposition: form-data; name="download_mode"

PENDING
------frontera
Content-Disposition: form-data; name="identification"

1710034065
------frontera--
```

Las columnas del archivo van separadas por tabulación, tal como las entrega el SRI; aquí se muestran dos filas (el archivo real
trae todas las del listado). Las partes `download_mode` e `identification` son opcionales.

**Ejemplo de body mínimo** — solo el archivo (modo `PENDING`, cliente tomado del archivo):

```bash
curl -X POST http://127.0.0.1:8765/v1/downloads/from-listing   -H "Authorization: Bearer mi-token"   -F "file=@listado-recibidos.txt"
```

**Ejemplo de body rechazado** — trae un campo que no existe en este endpoint (`sri_password`), responde `422` `INVALID_PARAMETERS`:

```bash
curl -X POST http://127.0.0.1:8765/v1/downloads/from-listing   -H "Authorization: Bearer mi-token"   -F "file=@listado-recibidos.txt" -F "sri_password=********"
```

**Ejemplo de petición** (archivo, modo e identificación, con `curl`):

```bash
curl -X POST http://127.0.0.1:8765/v1/downloads/from-listing   -H "Authorization: Bearer mi-token"   -F "file=@listado-recibidos.txt" -F "download_mode=PENDING" -F "identification=1710034065"
```

**Respuestas:**

| Código | Cuándo | Cuerpo |
|---|---|---|
| `202` | Trabajo creado en `QUEUED`. Cabecera `Location: /v1/downloads/{job_id}` | `{"job_id", "status": "QUEUED", "effective_date_from", "effective_date_to"}` (el rango sale de las claves) |
| `401` / `403` | Problemas con el token | Error, ver sección 8 |
| `409` | Ya hay un trabajo activo | Error `JOB_IN_PROGRESS` con el avance del trabajo activo |
| `413` | El archivo supera el tamaño máximo | Error `LISTING_TOO_LARGE` |
| `422` | Falta el archivo, campo desconocido o inválido | Error `INVALID_PARAMETERS` |
| `422` | Archivo vacío, sin las 12 columnas, sin claves válidas o con más de un receptor | Error `INVALID_LISTING_FILE`, el mensaje explica el motivo |
| `422` | `identification` distinta del receptor del archivo | Error `LISTING_IDENTIFICATION_MISMATCH` |
| `500` | Error inesperado | Error `INTERNAL_ERROR` |

El trabajo creado tiene `kind` `LISTING`; se consulta con [`GET /v1/downloads/{job_id}`](#63-get-v1downloadsjob_id--consultar-un-trabajo),
se cancela con `DELETE` y, si quedan claves faltantes, se reintenta con `POST /v1/downloads/{job_id}/retry`. Nunca pasa
por `AWAITING_CAPTCHA`. Subir dos veces el mismo listado con `PENDING` no vuelve a descargar lo ya descargado, salvo los XML que ya no estén en la carpeta (por ejemplo, si los borró): esos se descargan de nuevo.

## 7. Estados y modos

**Estados de un trabajo (`status`):**

| Estado | Significado | ¿Final? |
|---|---|---|
| `QUEUED` | Aceptado, en espera de empezar | No |
| `RUNNING` | En ejecución | No |
| `AWAITING_CAPTCHA` | Esperando que una persona resuelva el captcha en la ventana de Edge (máximo 5 minutos) | No |
| `COMPLETED` | Terminó; ver `outcome` (`COMPLETED` o `COMPLETED_WITH_MISSING`) | Sí |
| `FAILED` | Terminó con un error de ejecución; ver `error` | Sí |
| `CANCELLED` | Cancelado con `DELETE` o por detención del servidor | Sí |

**Modos de descarga (`download_mode`):**

| Modo | Qué consulta | Cuándo usarlo |
|---|---|---|
| `PENDING` (por defecto) | Claves nuevas, `FALTANTE`, o `DESCARGADO` cuyo XML ya no está en la carpeta de su mes | Uso normal y reanudación |
| `FAILED_ONLY` | Solo claves `FALTANTE` o `NO_AUTORIZADO` | Corregir lo que no se pudo obtener |
| `ALL` | Todas las claves válidas del período, sin importar su estado previo; vuelve a guardar XML y PDF y regenera la base local y el Excel sin duplicar | Carga inicial de un usuario nuevo o repoblar datos |

Las claves inválidas no se consultan en ningún modo.

## 8. Errores

Toda respuesta de error tiene esta forma, con el mensaje en español y sin datos sensibles:

```json
{ "error": { "code": "JOB_NOT_FOUND", "message": "No existe un trabajo con ese identificador.", "details": null } }
```

`details` solo aparece cuando el error trae información adicional (hoy, `JOB_IN_PROGRESS`).

**Errores HTTP:**

| HTTP | `code` | Cuándo ocurre | Qué hacer |
|---|---|---|---|
| 400 | `HOST_NOT_ALLOWED` | La cabecera `Host` de la petición no figura en `[inbound] allowed_hosts` de `config/allowlist.toml` | Llamar a la API con un host permitido o agregarlo a la lista y reiniciar el motor |
| 401 | `TOKEN_MISSING` | Falta la cabecera `Authorization`, no usa `Bearer` o el token está vacío | Enviar `Authorization: Bearer <token>` |
| 401 | `TOKEN_INVALID` | El token no es válido | Obtener un token válido |
| 401 | `TOKEN_EXPIRED` | El token expiró | Renovar el token |
| 401 | `TOKEN_REVOKED` | El token fue revocado | Obtener un token nuevo |
| 401 | `SESSION_INVALID` | La sesión de la aplicación que emitió el token no es válida (no es la sesión del SRI) | Volver a iniciar sesión en la aplicación |
| 401 | `SESSION_EXPIRED` | Esa sesión expiró | Volver a iniciar sesión en la aplicación |
| 403 | `INSUFFICIENT_PERMISSIONS` | El token no tiene permiso para la operación | Usar un token con permisos |
| 404 | `JOB_NOT_FOUND` | No existe un trabajo con ese `job_id` (o se perdió al reiniciar el servidor) | Revisar el `job_id` |
| 404 | `ROUTE_NOT_FOUND` | La ruta no existe | Revisar la URL |
| 405 | `METHOD_NOT_ALLOWED` | La ruta no admite ese método HTTP | Usar el método correcto |
| 409 | `JOB_IN_PROGRESS` | Ya hay un trabajo activo; trae su avance en `details.active_job` | Esperar a que termine o cancelarlo |
| 409 | `JOB_ALREADY_FINISHED` | Se intentó cancelar un trabajo ya terminado | Nada que cancelar |
| 409 | `JOB_NOT_RETRYABLE` | El trabajo no tiene claves faltantes | Nada que reintentar |
| 422 | `INVALID_PARAMETERS` | Datos faltantes, desconocidos o inválidos | Corregir según el mensaje |
| 413 | `LISTING_TOO_LARGE` | El listado subido supera el tamaño máximo configurado | Subir un archivo más pequeño o aumentar `SRI_DESCARGAS_LISTING_MAX_BYTES` |
| 422 | `INVALID_LISTING_FILE` | El listado subido está vacío, no trae las 12 columnas del SRI, no tiene claves válidas o trae más de un receptor | Subir el listado tal como lo descarga el SRI, de un solo cliente |
| 422 | `LISTING_IDENTIFICATION_MISMATCH` | La `identification` enviada no coincide con el receptor del listado | Enviar la identificación del receptor o no enviarla |
| 500 | `INTERNAL_ERROR` | Error inesperado | Revisar la bitácora y reportar |

**Errores de ejecución** (aparecen en el campo `error` de un trabajo `FAILED`; la consulta responde `200`):

| `code` | Cuándo ocurre | Qué hacer |
|---|---|---|
| `SRI_CREDENTIALS_REJECTED` | El portal rechazó la identificación o la clave; no se reintenta para no bloquear la cuenta | Verificar las credenciales y crear otro trabajo |
| `SRI_UNAVAILABLE` | El portal del SRI no responde | Reintentar más tarde |
| `CAPTCHA_TIMEOUT` | No se resolvió el captcha en 5 minutos | Crear el trabajo cuando alguien pueda atender la ventana de Edge |
| `STORAGE_ERROR` | No se pudo escribir en la carpeta de destino (por ejemplo, disco lleno) | Liberar espacio y crear otro trabajo |
| `INTERNAL_ERROR` | Error inesperado durante la ejecución | Revisar la bitácora y reportar |

**Detalle de `JOB_IN_PROGRESS`:** `details.active_job` trae `job_id`, `status`, `step`, `current_month`,
`current_day`, `downloaded`, `total`, `remaining`, `percentage`, `started_at`, `elapsed_seconds`,
`estimated_remaining_seconds`, `date_from`, `date_to`, `voucher_types` e `identification` con el RUC parcialmente
oculto (por ejemplo `17xxxxxxxx001`).

## 9. Dónde quedan los archivos

Los archivos y los logs usan las carpetas configuradas al arrancar el servidor
([ADR-008](../adr/ADR-008-estructura-carpetas-salida.md)):

```
<destino>\<identificación>\<AAAA-MM>\
├── listados\                                      reportes .txt originales del SRI
├── xml\<clave>.xml                                XML autorizado
├── pdf\<clave>.pdf                                RIDE
└── comprobantes_<identificación>_<AAAA-MM>.xlsx   Excel del mes
```

Las carpetas raíz de `<destino>` y de los logs se definen al arrancar con `SRI_DESCARGAS_OUTPUT_DIR` y
`SRI_DESCARGAS_LOGS_DIR` (o `--output-dir` y `--logs-dir`; el argumento prevalece). Ambas admiten `~` y variables de
entorno de Windows como `%LOCALAPPDATA%`. Al arrancar, el servidor las crea si no existen y comprueba que puede
escribir en ellas; si no puede, no arranca, muestra en español la carpeta afectada y la opción para cambiarla, y
termina con código 1. No se piden en la API: un campo `output_dir` en el cuerpo se rechaza con `422`.

El mes `AAAA-MM` es el **mes de emisión** del comprobante. Las rutas que devuelve `summary.outputs` son absolutas y
contienen la identificación completa del cliente.

## 10. Privacidad y seguridad

- Por defecto el servidor solo acepta conexiones desde el propio equipo (`127.0.0.1`); el host de escucha y los
  `Host` aceptados salen de la lista blanca, y CORS solo se concede a los orígenes que figuren en ella.
- El motor solo se conecta a los dominios de `[outbound] allowed_domains`.
- La clave del SRI y el token nunca se guardan, se escriben en logs ni se devuelven en respuestas.
- Los mensajes de error no repiten los valores recibidos.
- En los logs y en el `409` el RUC se muestra parcialmente oculto.
- Usar datos ficticios en las pruebas; nunca identificaciones ni claves reales de contribuyentes.

## 11. Cómo mantener este manual

Cada vez que se crea o modifica un endpoint, un campo, un tipo, un estado o un código de error, se actualiza en el
mismo cambio:

1. Este manual (sección del endpoint, tablas de campos y de errores, estado en la sección 2).
2. El contrato técnico en [`docs/architecture/api-descargas/`](../architecture/api-descargas/README.md).
3. La documentación OpenAPI del endpoint (resumen, descripción, modelos y ejemplos), que se publica en `/docs`.
4. Los **ejemplos de body**: todo endpoint que recibe cuerpo lleva en este manual el body de ejemplo completo, el mínimo y
   uno rechazado, además del `curl`; y todo endpoint sin cuerpo lo dice de forma explícita («Body: ninguno»).

Las pruebas del [estándar de API](../standards/api.md) verifican que todo endpoint registrado y todo código de error
del catálogo aparezcan en este manual y que todo endpoint tenga su documentación OpenAPI completa.
