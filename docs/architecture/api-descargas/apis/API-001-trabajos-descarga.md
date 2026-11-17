# API-001: Trabajos de descarga

Ciclo de vida del [trabajo de descarga](../models/MD-002-trabajo-descarga.md) bajo `/v1/downloads`: creación,
consulta de estado, cancelación y reintento de las claves `FALTANTE` (FR-001, FR-012, FR-021, FR-024, FR-025 del
[SRS-001](../../../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md)). Servidor local en
`http://127.0.0.1:8765` (puerto por defecto, configurable al arrancar) ([ADR-006](../../../adr/ADR-006-api-http-local-fastapi.md)). No cubre la salud del
servicio ([API-002](API-002-salud-servicio.md)) ni un listado de trabajos.

## Operaciones

| Ancla | Método y ruta | Operación | Descripción |
| ----- | ------------- | --------- | ----------- |
| [#post-downloads](#post-downloads) | `POST /v1/downloads` | Crear trabajo de descarga | Valida los datos del cliente y encola la descarga |
| [#get-downloads-job-id](#get-downloads-job-id) | `GET /v1/downloads/{job_id}` | Consultar trabajo | Estado, progreso, resumen y error del trabajo |
| [#delete-downloads-job-id](#delete-downloads-job-id) | `DELETE /v1/downloads/{job_id}` | Cancelar trabajo | Detiene un trabajo en curso conservando lo procesado |
| [#post-downloads-job-id-retry](#post-downloads-job-id-retry) | `POST /v1/downloads/{job_id}/retry` | Reintentar claves faltantes | Crea un trabajo nuevo que consulta solo las claves `FALTANTE` |

---

<a id="post-downloads"></a>
### `POST /v1/downloads` — Crear trabajo de descarga

Recibe los datos de un cliente, los valida sin abrir el navegador, fija el rango efectivo (recortando `date_to` al día
actual si cae en el mes en curso y es posterior a hoy) y crea un trabajo en `QUEUED` que se ejecuta en segundo plano.
Solo puede haber un trabajo activo a la vez (BR-01). La carpeta de destino y la de logs no se envían: son
configuración del servidor ([MD-001](../models/MD-001-solicitud-descarga.md#carpetas-de-salida-y-de-logs-fuera-de-la-solicitud)).

**Request**

| Parámetro | Ubicación | Tipo | Requerido | Descripción |
| --------- | --------- | ---- | --------- | ----------- |
| Authorization | header | string (`Bearer <token>`) | Sí | Token de la aplicación consumidora |
| Content-Type | header | `application/json` | Sí | — |
| (cuerpo) | body | [MD-001](../models/MD-001-solicitud-descarga.md) | Sí | `identification`, `sri_password`, `date_from`, `date_to` y `voucher_types`, obligatorios; `download_mode`, opcional (por defecto `PENDING`); cualquier otro campo (p. ej. `output_dir`) → `422` |

```json
{
  "identification": "1790012345001",
  "sri_password": "********",
  "date_from": "2026-01-01",
  "date_to": "2026-11-30",
  "voucher_types": ["01", "04", "07"],
  "download_mode": "ALL"
}
```

**Reglas del cuerpo** (detalle en [MD-001](../models/MD-001-solicitud-descarga.md#reglas-del-período); «hoy» es la fecha
local del equipo al recibir la petición):

- `identification`: cédula de 10 dígitos o RUC de 13 terminado en `001`, con dígito verificador válido.
- `date_from` y `date_to`: formato `YYYY-MM-DD` y fecha existente; `date_from` ≤ `date_to`; `date_from` ≤ hoy; el mes de `date_to` no es futuro; como máximo 12 meses calendario.
- Si `date_to` cae en el mes en curso y es posterior a hoy, se recorta a hoy: la petición se acepta y la respuesta informa el rango efectivo (`effective_date_from`, `effective_date_to`).
- `voucher_types`: obligatorio, al menos un código del catálogo, sin duplicados ni valor por defecto.
- `download_mode`: opcional; `PENDING` (por defecto: claves sin estado o `FALTANTE`), `FAILED_ONLY` (solo `FALTANTE` y `NO_AUTORIZADO`) o `ALL` (todas las válidas, vuelve a guardar XML y PDF y regenera base local y Excel sin duplicar). Cualquier otro valor → `422`. Las claves `INVÁLIDA` no se consultan en ningún modo y el límite de 12 meses se mantiene ([MD-001](../models/MD-001-solicitud-descarga.md#modos-de-descarga)).

**Responses**

| Código | Condición | Cuerpo |
| ------ | --------- | ------ |
| 202 | Trabajo creado en `QUEUED`; cabecera `Location: /v1/downloads/{job_id}` | `{ "job_id": string (UUID v4), "status": "QUEUED", "effective_date_from": date, "effective_date_to": date }` |
| 401 | Sin token (`TOKEN_MISSING`) o token rechazado por `TokenValidator` (`TOKEN_INVALID`, `TOKEN_EXPIRED`, `TOKEN_REVOKED`, `SESSION_INVALID`, `SESSION_EXPIRED`) | [MD-006](../models/MD-006-error-api.md) |
| 403 | `INSUFFICIENT_PERMISSIONS` | [MD-006](../models/MD-006-error-api.md) |
| 422 | `INVALID_PARAMETERS`: JSON mal formado; campo faltante, desconocido o inválido según [MD-001](../models/MD-001-solicitud-descarga.md); fecha inexistente, `date_from` > `date_to`, `date_from` posterior a hoy, mes futuro en `date_to`, rango de más de 12 meses; `voucher_types` ausente, vacío, con duplicados o con un código desconocido; `download_mode` con un valor desconocido | [MD-006](../models/MD-006-error-api.md) |
| 409 | `JOB_IN_PROGRESS`: ya hay un trabajo en `QUEUED`, `RUNNING` o `AWAITING_CAPTCHA`; no se crea otro y `error.details.active_job` informa su avance | [MD-006](../models/MD-006-error-api.md) con `details` |
| 500 | `INTERNAL_ERROR` | [MD-006](../models/MD-006-error-api.md) |

Respuesta `202` con hoy = `2026-11-16` (el `date_to` pedido, `2026-11-30`, se recortó al día actual):

```json
{
  "job_id": "3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
  "status": "QUEUED",
  "effective_date_from": "2026-01-01",
  "effective_date_to": "2026-11-16"
}
```

```json
{
  "error": {
    "code": "INVALID_PARAMETERS",
    "message": "El rango de fechas no puede superar 12 meses (date_from a date_to)."
  }
}
```

Respuesta `409` con el avance del trabajo activo (forma completa de `details` en
[MD-006](../models/MD-006-error-api.md)):

```json
{
  "error": {
    "code": "JOB_IN_PROGRESS",
    "message": "Ya hay una descarga en curso (17xxxxxxxx001, 21 %). Espere a que termine o cancélela antes de iniciar otra.",
    "details": {
      "active_job": {
        "job_id": "3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
        "status": "RUNNING",
        "step": "DOWNLOADING_XML",
        "current_month": "2026-03",
        "current_day": "2026-03-14",
        "downloaded": 87,
        "total": 412,
        "remaining": 322,
        "percentage": 21,
        "started_at": "2026-11-16T09:12:05-05:00",
        "elapsed_seconds": 214,
        "estimated_remaining_seconds": 515,
        "date_from": "2026-01-01",
        "date_to": "2026-11-30",
        "voucher_types": ["01", "04", "07"],
        "identification": "17xxxxxxxx001"
      }
    }
  }
}
```

<a id="get-downloads-job-id"></a>
### `GET /v1/downloads/{job_id}` — Consultar trabajo

Devuelve el estado, el paso en curso, el mes y el día en proceso, el progreso (descargados, total, faltantes por
procesar y porcentaje), la hora de inicio, el tiempo transcurrido y el estimado restante, el rango efectivo y, en un
estado terminal, el resumen y el error del trabajo. La aplicación consumidora la consulta periódicamente hasta que el
trabajo termina (FR-012, AC-006 de US-002).

**Request**

| Parámetro | Ubicación | Tipo | Requerido | Descripción |
| --------- | --------- | ---- | --------- | ----------- |
| Authorization | header | string (`Bearer <token>`) | Sí | Token de la aplicación consumidora |
| job_id | path | string (UUID v4) | Sí | Identificador devuelto al crear el trabajo |

**Responses**

| Código | Condición | Cuerpo |
| ------ | --------- | ------ |
| 200 | Trabajo encontrado, en cualquier estado (incluido `FAILED`: el error de ejecución va en el campo `error`) | [MD-002](../models/MD-002-trabajo-descarga.md), con `progress` según [MD-003](../models/MD-003-progreso-trabajo.md) |
| 401 | Errores de token (ver `POST /v1/downloads`) | [MD-006](../models/MD-006-error-api.md) |
| 403 | `INSUFFICIENT_PERMISSIONS` | [MD-006](../models/MD-006-error-api.md) |
| 404 | `JOB_NOT_FOUND` | [MD-006](../models/MD-006-error-api.md) |
| 500 | `INTERNAL_ERROR` | [MD-006](../models/MD-006-error-api.md) |

```json
{
  "job_id": "3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
  "kind": "DOWNLOAD",
  "retry_of": null,
  "status": "COMPLETED",
  "outcome": "COMPLETED_WITH_MISSING",
  "date_from": "2026-01-01",
  "date_to": "2026-11-30",
  "effective_date_from": "2026-01-01",
  "effective_date_to": "2026-11-16",
  "voucher_types": ["01", "04", "07"],
  "download_mode": "PENDING",
  "created_at": "2026-11-16T09:12:04-05:00",
  "started_at": "2026-11-16T09:12:05-05:00",
  "finished_at": "2026-11-16T09:31:40-05:00",
  "progress": {
    "step": "FINISHED",
    "message": "Descarga terminada con 3 comprobantes faltantes",
    "current_month": null,
    "current_day": null,
    "downloaded": 409,
    "total": 413,
    "remaining": 0,
    "percentage": 100,
    "elapsed_seconds": 1175,
    "estimated_remaining_seconds": 0
  },
  "summary": {
    "totals": { "listed": 415, "invalid": 1, "valid": 414, "downloaded": 410, "not_authorized": 1, "missing": 3, "outside_requested_period": 2 },
    "not_downloaded": [],
    "outputs": []
  },
  "error": null
}
```

Ejemplo de trabajo `FAILED` (la consulta responde `200`):

```json
{
  "job_id": "3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
  "kind": "DOWNLOAD",
  "retry_of": null,
  "status": "FAILED",
  "outcome": null,
  "date_from": "2026-01-01",
  "date_to": "2026-10-31",
  "effective_date_from": "2026-01-01",
  "effective_date_to": "2026-10-31",
  "voucher_types": ["01", "03", "04", "05", "06", "07"],
  "download_mode": "PENDING",
  "created_at": "2026-11-16T09:12:04-05:00",
  "started_at": "2026-11-16T09:12:05-05:00",
  "finished_at": "2026-11-16T09:17:05-05:00",
  "progress": {
    "step": "FINISHED",
    "message": "El captcha no se resolvió a tiempo",
    "current_month": null,
    "current_day": null,
    "downloaded": 0,
    "total": null,
    "remaining": null,
    "percentage": 0,
    "elapsed_seconds": 300,
    "estimated_remaining_seconds": 0
  },
  "summary": { "totals": { "listed": 0, "invalid": 0, "valid": 0, "downloaded": 0, "not_authorized": 0, "missing": 0, "outside_requested_period": 0 }, "not_downloaded": [], "outputs": [] },
  "error": { "code": "CAPTCHA_TIMEOUT", "message": "No se resolvió el captcha en 5 minutos. Vuelva a crear la descarga cuando pueda atender la ventana de Edge." }
}
```

<a id="delete-downloads-job-id"></a>
### `DELETE /v1/downloads/{job_id}` — Cancelar trabajo

Cancela un trabajo en `QUEUED`, `RUNNING` o `AWAITING_CAPTCHA`: conserva el estado de las claves ya procesadas,
cierra el navegador y deja el trabajo en `CANCELLED` (FR-017, FR-024).

**Request**

| Parámetro | Ubicación | Tipo | Requerido | Descripción |
| --------- | --------- | ---- | --------- | ----------- |
| Authorization | header | string (`Bearer <token>`) | Sí | Token de la aplicación consumidora |
| job_id | path | string (UUID v4) | Sí | Trabajo a cancelar |

**Responses**

| Código | Condición | Cuerpo |
| ------ | --------- | ------ |
| 200 | Trabajo cancelado; responde cuando ya se detuvo (navegador cerrado, estado de claves guardado) | [MD-002](../models/MD-002-trabajo-descarga.md) con `status = CANCELLED` |
| 401 | Errores de token (ver `POST /v1/downloads`) | [MD-006](../models/MD-006-error-api.md) |
| 403 | `INSUFFICIENT_PERMISSIONS` | [MD-006](../models/MD-006-error-api.md) |
| 404 | `JOB_NOT_FOUND` | [MD-006](../models/MD-006-error-api.md) |
| 409 | `JOB_ALREADY_FINISHED`: el trabajo está en `COMPLETED`, `FAILED` o `CANCELLED` | [MD-006](../models/MD-006-error-api.md) |
| 500 | `INTERNAL_ERROR` | [MD-006](../models/MD-006-error-api.md) |

```json
{
  "job_id": "3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
  "kind": "DOWNLOAD",
  "retry_of": null,
  "status": "CANCELLED",
  "outcome": null,
  "date_from": "2026-01-01",
  "date_to": "2026-10-31",
  "effective_date_from": "2026-01-01",
  "effective_date_to": "2026-10-31",
  "voucher_types": ["01", "03", "04", "05", "06", "07"],
  "download_mode": "PENDING",
  "created_at": "2026-11-16T09:12:04-05:00",
  "started_at": "2026-11-16T09:12:05-05:00",
  "finished_at": "2026-11-16T09:20:11-05:00",
  "progress": {
    "step": "FINISHED",
    "message": "Descarga cancelada",
    "current_month": null,
    "current_day": null,
    "downloaded": 120,
    "total": 412,
    "remaining": 292,
    "percentage": 29,
    "elapsed_seconds": 486,
    "estimated_remaining_seconds": 0
  },
  "summary": { "totals": { "listed": 415, "invalid": 1, "valid": 414, "downloaded": 120, "not_authorized": 0, "missing": 0, "outside_requested_period": 0 }, "not_downloaded": [], "outputs": [] },
  "error": null
}
```

<a id="post-downloads-job-id-retry"></a>
### `POST /v1/downloads/{job_id}/retry` — Reintentar claves faltantes

Crea un trabajo nuevo (`kind = RETRY`) que consulta en el web service solo las claves `FALTANTE` del trabajo
indicado, sin iniciar sesión en el portal ni requerir la clave del SRI (FR-025). Sin cuerpo.

**Request**

| Parámetro | Ubicación | Tipo | Requerido | Descripción |
| --------- | --------- | ---- | --------- | ----------- |
| Authorization | header | string (`Bearer <token>`) | Sí | Token de la aplicación consumidora |
| job_id | path | string (UUID v4) | Sí | Trabajo terminado cuyas claves `FALTANTE` se reintentan |

**Responses**

| Código | Condición | Cuerpo |
| ------ | --------- | ------ |
| 202 | Trabajo de reintento creado en `QUEUED`; cabecera `Location: /v1/downloads/{nuevo job_id}` | `{ "job_id": string (UUID v4, nuevo), "status": "QUEUED", "effective_date_from": date, "effective_date_to": date }` (rango efectivo heredado del trabajo original) |
| 401 | Errores de token (ver `POST /v1/downloads`) | [MD-006](../models/MD-006-error-api.md) |
| 403 | `INSUFFICIENT_PERMISSIONS` | [MD-006](../models/MD-006-error-api.md) |
| 404 | `JOB_NOT_FOUND` | [MD-006](../models/MD-006-error-api.md) |
| 409 | `JOB_IN_PROGRESS`: hay un trabajo activo (incluido el propio `job_id` si aún no terminó); no se crea el reintento y `error.details.active_job` informa el avance del activo, igual que en [`POST /v1/downloads`](#post-downloads) | [MD-006](../models/MD-006-error-api.md) con `details` |
| 409 | `JOB_NOT_RETRYABLE`: el trabajo terminó sin claves `FALTANTE` (`summary.totals.missing = 0`) | [MD-006](../models/MD-006-error-api.md) |
| 500 | `INTERNAL_ERROR` | [MD-006](../models/MD-006-error-api.md) |

```json
{
  "job_id": "9b7e4a10-2c3d-4f5e-8a6b-1c2d3e4f5a6b",
  "status": "QUEUED",
  "effective_date_from": "2026-01-01",
  "effective_date_to": "2026-11-16"
}
```

## Notas

- **Autenticación:** todas las operaciones del grupo exigen `Authorization: Bearer <token>`, validada por el puerto `TokenValidator` (estándar [`api/autenticacion-bearer`](../../../standards/api.md)); en esta versión cualquier token no vacío es válido (FR-022). El token nunca se escribe en logs, bitácora ni respuestas.
- **Orden de comprobación** de cada petición: token (`401`/`403`) → existencia del trabajo (`404`) → cuerpo (`422`) → reglas de estado (`409`). Así un `POST` inválido nunca ocupa el turno de un trabajo ni abre el navegador.
- **Un trabajo a la vez:** la comprobación de «trabajo activo» y la creación del nuevo trabajo son atómicas; dos `POST` simultáneos producen un `202` y un `409` `JOB_IN_PROGRESS`. El `409` es informativo: lleva en `error.details.active_job` el avance del trabajo activo con la identificación parcialmente oculta, nunca la clave del SRI ni el token.
- **Rango efectivo y recorrido:** el trabajo procesa de `effective_date_from` a `effective_date_to`, mes a mes y día a día, sin pasar del día actual (FR-003, BR-03). Un reintento hereda `date_from`, `date_to`, el rango efectivo, `voucher_types` y `download_mode` (informativo) del trabajo original y consulta solo sus claves `FALTANTE`; su `202` tiene la misma forma que el de `POST /v1/downloads`.
- **Configuración del servidor:** el puerto, `<destino>` y la carpeta de logs se fijan al arrancar (variable de entorno o argumento); si no se puede crear o escribir en `<destino>` o en logs, el servidor no arranca y la API no está disponible ([FL-001](../flows/FL-001-ciclo-vida-trabajo.md#arranque-del-servidor)).
- **Errores:** todo error usa el formato de [MD-006](../models/MD-006-error-api.md), incluidas las rutas inexistentes (`404` `ROUTE_NOT_FOUND`) y los métodos no permitidos (`405` `METHOD_NOT_ALLOWED`); los errores de ejecución no son errores HTTP: se consultan con `GET` en el campo `error` del trabajo `FAILED`.
- **Privacidad:** `sri_password` solo se recibe en `POST /v1/downloads` y nunca aparece en una respuesta, un log ni la bitácora (NFR-004); la identificación no se devuelve en la representación del trabajo y, en el `409` `JOB_IN_PROGRESS`, solo parcialmente oculta. Las rutas de `summary.outputs` son absolutas y contienen la identificación completa (decisión del usuario; excepción del estándar [`api/sin-secretos-en-logs`](../../../standards/api.md)).
- **Red:** el servidor escucha por defecto en `127.0.0.1`; host y puerto se configuran con `SRI_DESCARGAS_HOST` y `SRI_DESCARGAS_PORT` (NFR-007, [ADR-010](../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md)); contrato OpenAPI en `/docs`, importable en Postman.
- **Sin paginación ni listado:** la API no expone `GET /v1/downloads`; el consumidor conserva los `job_id` que recibe.
- Ciclo de vida completo y comportamiento ante errores en [FL-001](../flows/FL-001-ciclo-vida-trabajo.md).
- Con el ejecutor `real` (`SRI_DESCARGAS_RUNNER`), `summary.totals` cumple `downloaded` + `not_authorized` + `missing` = `valid` en un trabajo `COMPLETED`; `summary.not_downloaded` lleva los motivos de `MISSING` con los códigos de [MD-005](../models/MD-005-clave-no-descargada.md) (`NOT_FOUND`, `RETRIES_EXHAUSTED`, `DATE_OUT_OF_RANGE`, `INVALID_XML`). Con el ejecutor `simulado` el resumen es ficticio.
