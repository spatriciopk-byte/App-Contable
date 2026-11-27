# FL-001: Ciclo de vida del trabajo de descarga

**Disparador:** la aplicación consumidora llama a [`POST /v1/downloads`](../apis/API-001-trabajos-descarga.md#post-downloads) (descarga), a [`POST /v1/downloads/from-listing`](../apis/API-003-descarga-desde-listado.md#post-downloads-from-listing) (descarga desde un listado subido) o a [`POST /v1/downloads/{job_id}/retry`](../apis/API-001-trabajos-descarga.md#post-downloads-job-id-retry) (reintento), con el servidor ya arrancado
**Actores / componentes:** aplicación consumidora, contador (resuelve el captcha en Edge), configuración de arranque del servidor, API local (`interfaces/api`), `TokenValidator`, registro de trabajos en memoria, casos de uso de descarga, adaptador del portal (`sri_portal`), adaptador del web service (`sri_web_service`), persistencia (base local y archivos), bitácora
**Resultado:** el [trabajo](../models/MD-002-trabajo-descarga.md) queda en un estado terminal consultable por `GET`: `COMPLETED` (`outcome` `COMPLETED` o `COMPLETED_WITH_MISSING`), `FAILED` (con `error.code`) o `CANCELLED`; el estado de cada clave procesada queda persistido en la base local

Describe cómo arranca el servidor con sus carpetas configuradas y cómo nace, avanza y termina un trabajo de descarga
en la API local: un solo trabajo activo a la vez (con `409` informativo), el recorte del rango al día actual, el
recorrido mes a mes y día a día, la espera del captcha, la cancelación, el reintento de claves `FALTANTE`, la
descarga desde un listado subido sin portal y el registro de los errores de ejecución. Fuera de alcance: el detalle de la descarga por clave (listados, web service,
RIDE, Excel), que pertenece a la capability del motor de descargas; aquí solo se ve como el paso «Ejecutar descarga».

<a id="arranque-del-servidor"></a>
## Arranque del servidor

Antes de aceptar cualquier petición, el proceso fija su configuración (sección 1.3 del
[SRS-001](../../../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md),
[ADR-006](../../../adr/ADR-006-api-http-local-fastapi.md), AC-013 y AC-015 de
[US-002](../../../specs/changes/user-stories/US-002-crear-consultar-trabajos-descarga/README.md)):

1. Elige el ambiente con `SRI_DESCARGAS_ENV` (`dev`, `qa` o `prod`), definida en el archivo `ambiente.env` o en el entorno del proceso y sin valor por defecto y lee el host (`SRI_DESCARGAS_HOST`), el puerto (`SRI_DESCARGAS_PORT`) y el archivo de lista blanca (`SRI_DESCARGAS_ALLOWLIST_FILE`) del argumento `--port`, de la variable de entorno, de un `.env` local o de `.env.<ambiente>`, en ese orden de precedencia; ninguno tiene valor por defecto en el código y un valor inválido o ausente termina el arranque con código 1. Lee además la carpeta `<destino>` (por defecto `Documentos\AppContable` del usuario) y la carpeta de logs (por defecto `%LOCALAPPDATA%\AppContable\logs\`, [ADR-005](../../../adr/ADR-005-bitacora-trazabilidad-bot.md)).
2. Si `<destino>` o la carpeta de logs no existen, intenta crearlas.
3. Comprueba que puede escribir en ambas.
4. Si no puede crear o escribir en alguna, **el servidor no arranca**: termina con un mensaje en español que nombra la carpeta afectada (sin credenciales) y un código de salida distinto de 0. No se abre el puerto, así que no hay respuesta HTTP que dar.
5. Si todo es correcto, escucha en el host y el puerto configurados (por defecto `127.0.0.1`). Las carpetas quedan fijas mientras el proceso viva; la API no permite cambiarlas.

## Flujo

```mermaid
sequenceDiagram
  actor C as Aplicación consumidora
  actor K as Contador
  participant A as API local
  participant T as TokenValidator
  participant R as Registro de trabajos (memoria)
  participant U as Caso de uso de descarga
  participant P as Portal SRI (Edge)
  participant W as Web service SRI

  Note over A: Arranque: puerto, destino y logs configurados y escribibles (si no, el servidor no arranca)
  C->>A: POST /v1/downloads (Bearer + MD-001)
  A->>T: Validar token
  alt Token ausente o rechazado
    A-->>C: 401 / 403 (MD-006)
  end
  A->>A: Validar cuerpo (MD-001) y fijar rango efectivo (recorte de date_to a hoy)
  alt Datos inválidos
    A-->>C: 422 INVALID_PARAMETERS
  end
  A->>R: Reservar turno y crear trabajo (atómico)
  alt Ya hay un trabajo activo
    R-->>A: avance del trabajo activo
    A-->>C: 409 JOB_IN_PROGRESS + details.active_job
  else Turno libre
    R-->>A: job_id, QUEUED
    A-->>C: 202 { job_id, status, effective_date_from, effective_date_to }
  end
  R->>U: Ejecutar trabajo en segundo plano (RUNNING, started_at)
  U->>P: Iniciar sesión (sesión guardada si sigue vigente)
  opt Aparece captcha
    U->>R: AWAITING_CAPTCHA
    K->>P: Resuelve el captcha en Edge (máx. 5 min)
    U->>R: RUNNING
  end
  loop Cada mes y cada día del rango efectivo, sin pasar de hoy
    U->>P: Obtener listado del día por tipo
    U->>R: progress.current_month / current_day
  end
  U->>W: Consultar XML de las claves que el download_mode selecciona (orden de fecha de emisión)
  U->>R: downloaded, remaining, percentage, estimated_remaining_seconds
  U->>R: COMPLETED + outcome + summary
  loop Hasta estado terminal
    C->>A: GET /v1/downloads/{job_id}
    A-->>C: 200 (MD-002)
  end
  opt Claves FALTANTE
    C->>A: POST /v1/downloads/{job_id}/retry
    A-->>C: 202 { job_id nuevo, QUEUED, rango efectivo heredado }
    R->>U: Ejecutar reintento (solo web service, sin portal)
  end
```

## Pasos

1. La **aplicación consumidora** envía `POST /v1/downloads` con `Authorization: Bearer <token>` y el cuerpo [MD-001](../models/MD-001-solicitud-descarga.md) (`identification`, `sri_password`, `date_from`, `date_to`, `voucher_types` y, opcional, `download_mode`; sin carpetas).
2. La **API local** valida el token con el **`TokenValidator`**; sin token responde `401` `TOKEN_MISSING`, y ante un rechazo del validador el `401`/`403` correspondiente ([MD-006](../models/MD-006-error-api.md)).
3. La **API local** valida el cuerpo según [MD-001](../models/MD-001-solicitud-descarga.md#reglas-del-período) con la fecha local de hoy: identificación con dígito verificador; fechas `YYYY-MM-DD` existentes, `date_from` ≤ `date_to`, `date_from` ≤ hoy, `date_to` sin mes futuro y rango de máximo 12 meses; `voucher_types` obligatorio, sin duplicados ni códigos desconocidos; `download_mode` ∈ `PENDING`, `FAILED_ONLY`, `ALL` (ausente → `PENDING`). Ante cualquier dato inválido responde `422` `INVALID_PARAMETERS` sin crear el trabajo ni abrir el navegador. Si es válido, fija el rango efectivo: `effective_date_from = date_from` y `effective_date_to = min(date_to, hoy)`.
4. El **registro de trabajos**, en una sola operación atómica, comprueba que no haya un trabajo en `QUEUED`, `RUNNING` o `AWAITING_CAPTCHA` y crea el trabajo en `QUEUED` con un `job_id` UUID v4, el rango pedido y el efectivo, los tipos, el `download_mode` resuelto y `progress.step = WAITING`. Si ya hay uno activo, la API responde `409` `JOB_IN_PROGRESS` con `error.details.active_job` (avance del trabajo activo e identificación parcialmente oculta); el trabajo activo sigue sin cambios.
5. La **API local** responde `202` con `{ job_id, status: "QUEUED", effective_date_from, effective_date_to }` y la cabecera `Location`.
6. El **registro de trabajos** lanza la ejecución en segundo plano, pasa el trabajo a `RUNNING` y fija `started_at`. El **caso de uso de descarga** registra el inicio en la **bitácora** (con la identificación parcialmente oculta) y abre Edge con un perfil nuevo (borra el anterior; se borra de nuevo al terminar) e inicia sesión (`progress.step = LOGGING_IN`).
7. Si el portal muestra un captcha, el **caso de uso** pasa el trabajo a `AWAITING_CAPTCHA` y espera hasta 5 minutos a que el **contador** lo resuelva en la ventana de Edge; al resolverse, vuelve a `RUNNING`.
7 bis. Si el portal responde «Captcha incorrecta» durante un listado, el **caso de uso** espera con pausas crecientes (20, 40, 80, 160 y 300 s), cierra Edge, abre una sesión nueva (perfil nuevo y login) y repite la misma consulta, de modo que el recorrido continúa donde se quedó; si agota las esperas, el trabajo termina `FAILED` con el aviso del SRI.
8. El **caso de uso** recorre el rango efectivo **mes a mes y día a día, sin pasar del día actual** (FR-003, BR-03), y obtiene del portal los listados de cada día y tipo seleccionado (`FETCHING_LISTINGS`), actualizando `progress.current_month` y `progress.current_day`. Con los listados completos selecciona las claves válidas según el `download_mode` ([MD-001](../models/MD-001-solicitud-descarga.md#modos-de-descarga)): sin estado o `FALTANTE` en `PENDING`; `FALTANTE` o `NO_AUTORIZADO` en `FAILED_ONLY`; todas en `ALL` (nunca las `INVÁLIDA`). Fija `progress.total` y las consulta en el web service en orden de fecha de emisión (`DOWNLOADING_XML`); en `ALL` vuelve a guardar XML y PDF y regenera la base local sin duplicar comprobantes (BR-02), actualizando `downloaded`, `remaining`, `percentage`, `current_month`/`current_day` y `estimated_remaining_seconds` ([MD-003](../models/MD-003-progreso-trabajo.md#cálculo-de-la-estimación)); después genera RIDE y Excel en `<destino>\<identificación>\<AAAA-MM>\` (`GENERATING_OUTPUTS`).
9. Al terminar, el **caso de uso** cierra el navegador, descarta `sri_password`, arma el [resumen](../models/MD-004-resumen-trabajo.md) y deja el trabajo en `COMPLETED` con `outcome = COMPLETED` si no quedan claves `FALTANTE`, o `COMPLETED_WITH_MISSING` si quedan; registra el resultado (`COMPLETADO` / `COMPLETADO_CON_FALTANTES`) en la bitácora.
10. La **aplicación consumidora** consulta `GET /v1/downloads/{job_id}` periódicamente hasta ver un estado terminal y muestra al contador el paso, el mes y día en proceso, el porcentaje, el tiempo transcurrido y el estimado restante, el resumen o el error.
11. **Cancelación:** en cualquier momento antes del estado terminal, la **aplicación consumidora** puede llamar `DELETE /v1/downloads/{job_id}`. El **caso de uso** se detiene en el siguiente punto seguro, conserva el estado de las claves ya procesadas, cierra el navegador, descarta `sri_password`, registra `INTERRUMPIDO` en la bitácora, y el trabajo queda en `CANCELLED`; la API responde `200` con el trabajo ya cancelado. Sobre un trabajo terminado responde `409` `JOB_ALREADY_FINISHED`.
12. **Reintento:** sobre un trabajo terminado con `summary.totals.missing > 0`, la **aplicación consumidora** llama `POST /v1/downloads/{job_id}/retry`. Con las mismas comprobaciones de token y de trabajo activo (pasos 2 y 4, incluido el `409` con `details.active_job`), el **registro de trabajos** crea un trabajo nuevo `kind = RETRY`, `retry_of = job_id`, con la identificación, el rango (pedido y efectivo), los tipos, el `download_mode` (solo informativo) y la lista de claves `FALTANTE` del original, y responde `202` con el nuevo `job_id`. El **caso de uso** consulta solo esas claves en el web service (sin portal, sin clave del SRI, sin `AWAITING_CAPTCHA`), regenera el Excel de los meses afectados en el `<destino>` configurado y termina como en el paso 9. Si el trabajo original no tiene claves `FALTANTE`, la API responde `409` `JOB_NOT_RETRYABLE`.

<a id="descarga-desde-listado-subido"></a>
## Descarga desde listado subido

Variante del ciclo de vida para un trabajo `kind = LISTING`
([US-015](../../../specs/changes/user-stories/US-015-descarga-desde-listado-subido/README.md),
[API-003](../apis/API-003-descarga-desde-listado.md)): el listado lo aporta la aplicación consumidora, así que el
trabajo no abre el portal ni pide la clave del SRI. Desde la selección de claves por `download_mode`, el trabajo
`DOWNLOAD` del paso 8 y el `LISTING` ejecutan el **mismo caso de uso compartido `DownloadFromListing`** (selección,
web service, estado por clave y conciliación), en el mismo proceso y sin HTTP interno (AC-007 de US-015).

```mermaid
sequenceDiagram
  actor C as Aplicación consumidora
  participant A as API local
  participant T as TokenValidator
  participant R as Registro de trabajos (memoria)
  participant L as DownloadFromListing
  participant W as Web service SRI

  C->>A: POST /v1/downloads/from-listing (Bearer + multipart: file, download_mode, identification?)
  A->>T: Validar token
  alt Token ausente o rechazado
    A-->>C: 401 / 403 (MD-006)
  end
  alt Archivo mayor al límite
    A-->>C: 413 LISTING_TOO_LARGE
  end
  A->>A: Validar campos y leer el listado en memoria (parse_listing)
  alt Campos, formato, claves o receptor inválidos
    A-->>C: 422 INVALID_PARAMETERS / INVALID_LISTING_FILE / LISTING_IDENTIFICATION_MISMATCH
  end
  A->>R: Reservar turno y crear trabajo LISTING (atómico)
  alt Ya hay un trabajo activo
    A-->>C: 409 JOB_IN_PROGRESS + details.active_job
  else Turno libre
    A-->>C: 202 { job_id, status, effective_date_from, effective_date_to } + Location
  end
  R->>L: Ejecutar en segundo plano (RUNNING, sin portal)
  L->>W: Consultar XML de las claves que el download_mode selecciona
  L->>R: progress, summary, COMPLETED / FAILED
  loop Hasta estado terminal
    C->>A: GET /v1/downloads/{job_id}
    A-->>C: 200 (MD-002, kind = LISTING)
  end
```

1. La **aplicación consumidora** envía `POST /v1/downloads/from-listing` con `Authorization: Bearer <token>` y un cuerpo `multipart/form-data` con la parte `file` (el `.txt` del SRI), `download_mode` (opcional, `PENDING` por defecto) e `identification` (opcional).
2. La **API local** valida el token como en el paso 2 y rechaza con `413` `LISTING_TOO_LARGE` un archivo mayor al límite configurado (5 MB por defecto), sin leerlo completo.
3. La **API local** valida los campos del formulario (`422` `INVALID_PARAMETERS`) y lee el archivo en memoria con `parse_listing`, la misma lectura del listado del portal: encabezado de 12 columnas separadas por tabulaciones en Latin-1, claves inválidas marcadas `INVÁLIDA`, repetidas contadas una vez, tipo y mes tomados de cada clave. Sin el encabezado esperado, sin ninguna clave válida o con más de una `IDENTIFICACION_RECEPTOR` (o un receptor vacío o inválido) responde `422` `INVALID_LISTING_FILE`; si `identification` llegó y no coincide con el receptor, `422` `LISTING_IDENTIFICATION_MISMATCH`. En ningún caso crea el trabajo.
4. Con el listado válido, fija el cliente (`IDENTIFICACION_RECEPTOR`), el período (`date_from` = `effective_date_from` = fecha de emisión más antigua de las claves válidas; `date_to` = `effective_date_to` = la más reciente, sin recorte) y `voucher_types` (los tipos presentes), y descarta el contenido del archivo: el trabajo guarda solo las claves.
5. El **registro de trabajos** reserva el turno y crea el trabajo `LISTING` en `QUEUED` con la misma operación atómica del paso 4 (incluido el `409` `JOB_IN_PROGRESS` con `details.active_job`); la API responde `202` con la cabecera `Location`.
6. El **registro de trabajos** lanza la ejecución: `RUNNING`, `started_at`, registro del inicio en la **bitácora** (identificación parcialmente oculta y conteos del listado, sin su contenido). No hay `LOGGING_IN`, `FETCHING_LISTINGS` ni `AWAITING_CAPTCHA`.
7. **`DownloadFromListing`** selecciona las claves por `download_mode`, las consulta en el web service en orden de fecha de emisión (`DOWNLOADING_XML`), registra el estado de cada clave en la base local sin duplicar (BR-02 y BR-04 de US-008), guarda cada XML en el mes que indica su clave y genera las salidas (`GENERATING_OUTPUTS`), como en el paso 8.
8. Termina como en el paso 9 (sin navegador que cerrar ni clave que descartar). La consulta, la cancelación y el reintento de sus claves `FALTANTE` siguen los pasos 10 a 12.

## Manejo de errores

| Paso | Error posible | Comportamiento esperado |
| ---- | ------------- | ----------------------- |
| Arranque | No se puede crear o escribir en `<destino>` o en la carpeta de logs | El servidor no arranca: mensaje en español con la carpeta afectada y código de salida distinto de 0; no se abre el puerto |
| 2 | Falta la cabecera, no es `Bearer` o el token está vacío | `401` `TOKEN_MISSING`; no se crea el trabajo |
| 2 | `TokenValidator` rechaza el token (inválido, expirado, revocado, sesión inválida o expirada, sin permisos) | `401` con `TOKEN_INVALID` / `TOKEN_EXPIRED` / `TOKEN_REVOKED` / `SESSION_INVALID` / `SESSION_EXPIRED`, o `403` `INSUFFICIENT_PERMISSIONS` |
| 3 | JSON mal formado, campo desconocido (p. ej. `output_dir`) o dato inválido: fecha inexistente, `date_from` > `date_to`, `date_from` posterior a hoy, mes futuro, más de 12 meses, `voucher_types` ausente, vacío o con duplicados, `download_mode` desconocido | `422` `INVALID_PARAMETERS`; el mensaje nombra el campo pero no repite su valor |
| 3 | `date_to` en el mes en curso y posterior a hoy | No es error: se recorta a hoy y el `202` informa `effective_date_to` |
| 4, 12, Listado 5 | Ya hay un trabajo activo | `409` `JOB_IN_PROGRESS` con `error.details.active_job`; el trabajo activo sigue sin cambios |
| Listado 2 | El archivo supera el límite configurado (5 MB por defecto) | `413` `LISTING_TOO_LARGE`; no se crea el trabajo ni se guarda el archivo |
| Listado 3 | Cuerpo que no es `multipart/form-data`, falta `file`, campo desconocido (p. ej. `sri_password`), `download_mode` desconocido o `identification` inválida | `422` `INVALID_PARAMETERS`; no se crea el trabajo |
| Listado 3 | Archivo vacío o sin las 12 columnas, sin claves válidas, con más de una `IDENTIFICACION_RECEPTOR` o con un receptor vacío o inválido | `422` `INVALID_LISTING_FILE` con el motivo (columnas faltantes, cantidad de receptores), sin repetir el contenido; no se crea el trabajo |
| Listado 3 | `identification` no coincide con el receptor del archivo | `422` `LISTING_IDENTIFICATION_MISMATCH`; no se crea el trabajo |
| Listado 7 | El web service falla o no se puede escribir | Igual que los pasos 8–9: claves `FALTANTE` (`RETRIES_EXHAUSTED`), o `FAILED` con `SRI_UNAVAILABLE`, `STORAGE_ERROR` o `INTERNAL_ERROR`; nunca `SRI_CREDENTIALS_REJECTED` ni `CAPTCHA_TIMEOUT` |
| 6–8 | El portal rechaza la identificación o la clave | Un solo intento, sin reintentar; trabajo `FAILED` con `error.code = SRI_CREDENTIALS_REJECTED`; navegador cerrado; bitácora `FALLIDO` con captura |
| 6, 8 | El portal no responde o falla tras 2 reintentos por paso (NFR-003) | Trabajo `FAILED` con `SRI_UNAVAILABLE`; claves ya procesadas conservadas; bitácora `FALLIDO` con captura |
| 7 | El captcha no se resuelve en 5 minutos | Trabajo `FAILED` con `CAPTCHA_TIMEOUT`; navegador cerrado; bitácora `FALLIDO` con captura |
| 8 | El web service falla para una clave (tiempo agotado, 3xx, 5xx, 429) | No falla el trabajo: la clave se reintenta según NFR-003 y, agotados los reintentos, queda `FALTANTE` (`RETRIES_EXHAUSTED`); el trabajo puede terminar `COMPLETED_WITH_MISSING`; `estimated_remaining_seconds` puede subir |
| 8–9 | No se puede escribir en `<destino>` o en la base local durante la ejecución (p. ej. disco lleno) | Trabajo `FAILED` con `STORAGE_ERROR`; claves ya procesadas conservadas; navegador cerrado; bitácora `FALLIDO` |
| 8–9 | El Excel del mes está abierto o bloqueado | No es error: se escribe `…_<HHMMSS>.xlsx` y su ruta aparece en `summary.outputs` (FR-015) |
| 6–9 | Excepción inesperada en la ejecución | Trabajo `FAILED` con `INTERNAL_ERROR`, mensaje sin trazas; detalle técnico solo en la bitácora |
| 11 | `DELETE` sobre un trabajo terminado | `409` `JOB_ALREADY_FINISHED` |
| 10–12 | `job_id` inexistente, mal formado o perdido al reiniciar el servidor | `404` `JOB_NOT_FOUND` |
| 12 | Trabajo terminado sin claves `FALTANTE` | `409` `JOB_NOT_RETRYABLE` |
| — | Ruta inexistente o método no permitido | `404` `ROUTE_NOT_FOUND` o `405` `METHOD_NOT_ALLOWED`, con el formato de [MD-006](../models/MD-006-error-api.md) |
| — | Se detiene el servidor con un trabajo activo | Se conserva el estado de las claves procesadas, se cierra el navegador y la bitácora registra `INTERRUMPIDO`; el trabajo se pierde de la memoria, y una consulta posterior responde `404` `JOB_NOT_FOUND`. Crear un trabajo nuevo con los mismos datos reanuda por clave (FR-011) |

## Notas

- Estados y transiciones válidas en [DG-001](../diagrams/DG-001-estados-trabajo.md); ubicación de cada componente en la arquitectura hexagonal en [DG-002](../diagrams/DG-002-componentes-api.md).
- `sri_password` existe solo en memoria entre el paso 1 y el estado terminal del trabajo; nunca pasa a la bitácora, a logs ni a respuestas (NFR-004). El token tampoco se registra.
- Al pasar a cualquier estado terminal se fija `finished_at`, `progress.step = FINISHED`, `progress.elapsed_seconds` queda fijo y se arma `summary` con lo procesado hasta ese momento.
- «Hoy» se fija al aceptar la petición: si el trabajo cruza la medianoche, `effective_date_to` no cambia.
- La aplicación consumidora decide el intervalo de consulta de `GET`; la API no impone uno.
- El límite de 12 meses por trabajo se mantiene en todos los modos: una carga inicial de más de 12 meses (típica de `ALL`) se hace encadenando trabajos, uno a la vez.
- El ejecutor lo elige `SRI_DESCARGAS_RUNNER` (`real` o `simulado`) sin cambiar los endpoints. El ejecutor real abre el navegador solo para los listados y lo cierra antes de descargar los XML (que usan el web service público); cada clave guarda su estado final en cuanto termina, de modo que una cancelación, la parada del servidor o un `STORAGE_ERROR` dejan lo ya descargado en `DESCARGADO` y un trabajo nuevo con los mismos datos reanuda por clave. Un reintento (`RETRY`) no abre el portal ni usa la clave del SRI.
- Un trabajo `LISTING` ([API-003](../apis/API-003-descarga-desde-listado.md)) comparte con el `DOWNLOAD` el caso de uso `DownloadFromListing` desde la selección de claves; el `DOWNLOAD` lo invoca con los listados del portal ya unidos y sin cambiar su comportamiento observable (AC-007 de US-015).

## Historial de cambios

| Fecha | Cambio | Origen |
| ----- | ------ | ------ |
| 2026-11-27 | Añadido el disparador `POST /v1/downloads/from-listing`, la sección «Descarga desde listado subido» (trabajo `kind = LISTING`, sin portal, caso de uso compartido `DownloadFromListing`) y sus filas de manejo de errores (`413` `LISTING_TOO_LARGE`, `422` `INVALID_LISTING_FILE` y `LISTING_IDENTIFICATION_MISMATCH`) | [US-015](../../../specs/changes/user-stories/US-015-descarga-desde-listado-subido/README.md) |
