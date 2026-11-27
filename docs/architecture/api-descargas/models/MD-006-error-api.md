# MD-006: Error de la API

DTO de transporte con el formato único de error de la API (estándar
[`api/formato-error`](../../../standards/api.md), FR-023 del
[SRS-001](../../../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md),
[ADR-006](../../../adr/ADR-006-api-http-local-fastapi.md)): cuerpo de toda respuesta HTTP de error y, sin el
envoltorio exterior, valor del campo `error` de un [trabajo](MD-002-trabajo-descarga.md) en `FAILED`. Incluye el
catálogo cerrado de códigos y el detalle del trabajo activo que acompaña a `JOB_IN_PROGRESS`.

## Campos

| Campo | Tipo | Requerido | Descripción | Validaciones / restricciones |
| ----- | ---- | --------- | ----------- | ---------------------------- |
| error | objeto | Sí | Envoltorio del error (solo en respuestas HTTP) | Único campo de primer nivel del cuerpo |
| error.code | enum (string, inglés, `UPPER_SNAKE_CASE`) | Sí | Código del catálogo | Uno de los códigos de las tablas siguientes |
| error.message | string (español) | Sí | Mensaje legible para el contador o el desarrollador | Sin trazas internas, nombres de clases ni rutas de código; sin token, sin clave del SRI, sin valores recibidos en la petición; identificación solo parcialmente oculta |
| error.details | objeto | No | Información adicional estructurada del error | Se omite cuando el código no la define. En esta versión solo la usa `JOB_IN_PROGRESS`, con la forma de la tabla `details` de `JOB_IN_PROGRESS`. Mismas restricciones de privacidad que `message` |

**`details` de `JOB_IN_PROGRESS`** (en `POST /v1/downloads` y en `POST /v1/downloads/{job_id}/retry`)

| Campo | Tipo | Requerido | Descripción | Validaciones / restricciones |
| ----- | ---- | --------- | ----------- | ---------------------------- |
| active_job | objeto | Sí | Avance del trabajo que ocupa el turno (AC-005 de [US-002](../../../specs/changes/user-stories/US-002-crear-consultar-trabajos-descarga/README.md)) | Una foto en el momento del rechazo; los valores salen del [trabajo](MD-002-trabajo-descarga.md) y de su [progreso](MD-003-progreso-trabajo.md) |
| active_job.job_id | string (UUID v4) | Sí | Identificador del trabajo activo | Permite al consumidor seguirlo con `GET /v1/downloads/{job_id}` o cancelarlo |
| active_job.status | enum | Sí | Estado del trabajo activo | `QUEUED` \| `RUNNING` \| `AWAITING_CAPTCHA` |
| active_job.step | enum | Sí | Paso en curso | `progress.step` |
| active_job.current_month | string (`YYYY-MM`) \| null | Sí | Mes en proceso | `progress.current_month` |
| active_job.current_day | string (date, `YYYY-MM-DD`) \| null | Sí | Día en proceso | `progress.current_day` |
| active_job.downloaded | integer | Sí | Claves descargadas | `progress.downloaded` |
| active_job.total | integer \| null | Sí | Claves a consultar | `progress.total` |
| active_job.remaining | integer \| null | Sí | Claves faltantes por procesar | `progress.remaining` |
| active_job.percentage | integer | Sí | Porcentaje procesado (0 a 100) | `progress.percentage` |
| active_job.started_at | datetime (ISO 8601 con zona horaria local) \| null | Sí | Hora de inicio | `started_at` del trabajo; `null` si sigue en `QUEUED` |
| active_job.elapsed_seconds | integer \| null | Sí | Tiempo transcurrido | `progress.elapsed_seconds` |
| active_job.estimated_remaining_seconds | integer \| null | Sí | Tiempo estimado restante | `progress.estimated_remaining_seconds`; `null` si aún no se puede estimar |
| active_job.date_from | string (date, `YYYY-MM-DD`) | Sí | Primer día solicitado | `date_from` del trabajo |
| active_job.date_to | string (date, `YYYY-MM-DD`) | Sí | Último día solicitado | `date_to` del trabajo |
| active_job.voucher_types | string[] | Sí | Tipos de comprobante del trabajo | `voucher_types` del trabajo |
| active_job.identification | string | Sí | Identificación del cliente del trabajo activo, **parcialmente oculta** | Conserva los 2 primeros y los 3 últimos dígitos y reemplaza el resto por `x` (`17xxxxxxxx001`; cédula `17xxxxx123`), con la misma función de ocultamiento de la bitácora (estándar de [observabilidad](../../../standards/observability.md)). Nunca la identificación completa, la clave del SRI ni el token |

**Catálogo de errores HTTP**

| HTTP | `code` | Condición |
| ---- | ------ | --------- |
| 400 | `HOST_NOT_ALLOWED` | La cabecera `Host` no figura en `[inbound] allowed_hosts` de la lista blanca ([ADR-011](../../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md)); se rechaza antes de autenticar y el mensaje no repite el valor recibido |
| 401 | `TOKEN_MISSING` | Falta la cabecera `Authorization`, no usa el esquema `Bearer` o el token está vacío |
| 401 | `TOKEN_INVALID` | `TokenValidator` rechaza el token como inválido |
| 401 | `TOKEN_EXPIRED` | `TokenValidator` informa token expirado |
| 401 | `TOKEN_REVOKED` | `TokenValidator` informa token revocado |
| 401 | `SESSION_INVALID` | `TokenValidator` informa que la sesión de la aplicación emisora del token no es válida (no es la sesión del SRI) |
| 401 | `SESSION_EXPIRED` | `TokenValidator` informa que esa sesión expiró |
| 403 | `INSUFFICIENT_PERMISSIONS` | `TokenValidator` informa que el token no tiene permiso para la operación |
| 404 | `JOB_NOT_FOUND` | No existe un trabajo con ese `job_id` en memoria (inexistente, con formato no UUID, o perdido al reiniciar el servidor) |
| 404 | `ROUTE_NOT_FOUND` | La ruta pedida no existe en la API |
| 405 | `METHOD_NOT_ALLOWED` | La ruta existe pero no admite el método HTTP usado |
| 409 | `JOB_IN_PROGRESS` | Ya hay un trabajo en `QUEUED`, `RUNNING` o `AWAITING_CAPTCHA` al crear una descarga, una descarga desde listado o un reintento (BR-01). Lleva `details.active_job` |
| 409 | `JOB_ALREADY_FINISHED` | Se intenta cancelar un trabajo en `COMPLETED`, `FAILED` o `CANCELLED` |
| 409 | `JOB_NOT_RETRYABLE` | Se pide reintentar un trabajo terminado que no tiene claves `FALTANTE` |
| 422 | `INVALID_PARAMETERS` | Cuerpo que no es JSON válido, campo faltante, de tipo incorrecto, desconocido o que incumple una validación de [MD-001](MD-001-solicitud-descarga.md) |
| 413 | `LISTING_TOO_LARGE` | *(Propuesto por US-015, pendiente de confirmar.)* El listado subido a [`POST /v1/downloads/from-listing`](../apis/API-003-descarga-desde-listado.md#post-downloads-from-listing) supera el tamaño máximo configurado (5 MB por defecto) |
| 422 | `INVALID_LISTING_FILE` | *(Propuesto por US-015, pendiente de confirmar.)* El listado subido está vacío o sin el encabezado de 12 columnas del SRI, no trae ninguna clave válida, trae más de una `IDENTIFICACION_RECEPTOR` o un receptor vacío o inválido; el mensaje da el motivo sin repetir el contenido |
| 422 | `LISTING_IDENTIFICATION_MISMATCH` | *(Propuesto por US-015, pendiente de confirmar.)* La `identification` enviada con el listado no coincide con su `IDENTIFICACION_RECEPTOR` |
| 500 | `INTERNAL_ERROR` | Error inesperado al atender la petición |

**Catálogo de errores de ejecución** (en el campo `error` de un trabajo `FAILED`; la petición HTTP que lo consulta responde `200`)

| `code` | Condición |
| ------ | --------- |
| `SRI_CREDENTIALS_REJECTED` | El portal rechaza la identificación o la clave; no se reintenta el inicio de sesión (FR-018) |
| `SRI_UNAVAILABLE` | El portal SRI en Línea no responde o falla tras 2 reintentos por paso (NFR-003) |
| `CAPTCHA_TIMEOUT` | El captcha no se resuelve en 5 minutos (FR-002) |
| `STORAGE_ERROR` | No se puede escribir en `<destino>` o en la base local durante la ejecución (p. ej. disco lleno) (FR-017) |
| `INTERNAL_ERROR` | Error inesperado durante la ejecución del trabajo |

Ejemplo de `409` `JOB_IN_PROGRESS`:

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

Ejemplo de `422` (sin `details`):

```json
{
  "error": {
    "code": "INVALID_PARAMETERS",
    "message": "voucher_types es obligatorio y debe incluir al menos un tipo de comprobante."
  }
}
```

Valor del campo `error` de un trabajo `FAILED`:

```json
{
  "code": "SRI_CREDENTIALS_REJECTED",
  "message": "El SRI rechazó la identificación o la clave. Verifique los datos del cliente; no se volvió a intentar para evitar el bloqueo de la cuenta."
}
```

## Notas

- En esta versión el `TokenValidator` real acepta cualquier token no vacío, así que el único error de autenticación que se produce es `TOKEN_MISSING`; `TOKEN_INVALID` a `INSUFFICIENT_PERMISSIONS` se verifican con un `TokenValidator` simulado (sección 8.1 del SRS-001, AC-029).
- Las respuestas `401` incluyen además la cabecera `WWW-Authenticate: Bearer` (RFC 6750).
- Los errores de validación del framework (cuerpo mal formado, tipos incorrectos) se traducen a `422` `INVALID_PARAMETERS` con este formato; la respuesta por defecto del framework (`{"detail": …}`) no se expone nunca, y el mensaje no repite el valor recibido (el detalle de validación por defecto incluye el `input`, que podría contener `sri_password`). Lo mismo para las rutas inexistentes (`404` `ROUTE_NOT_FOUND`) y los métodos no permitidos (`405` `METHOD_NOT_ALLOWED`), que el framework responde por defecto con `{"detail": …}`.
- `details` es opcional en el formato ([ADR-006](../../../adr/ADR-006-api-http-local-fastapi.md)); un consumidor DEBE tolerar su ausencia en cualquier código y no depender de él fuera de `JOB_IN_PROGRESS`. El campo `error` de un trabajo `FAILED` no lleva `details`.
- El `409` `JOB_IN_PROGRESS` es **informativo**: no crea ningún trabajo ni altera el activo; el consumidor puede mostrar el avance de `details.active_job` y seguir consultándolo con `GET /v1/downloads/{job_id}`.
- Los textos de `message` de los ejemplos son orientativos; los mensajes definitivos se fijan al implementar, en español y sin datos sensibles.
- `LISTING_TOO_LARGE`, `INVALID_LISTING_FILE` y `LISTING_IDENTIFICATION_MISMATCH` son propuestos por US-015 y aún no existen en `ErrorCode`; se confirman al planificar ([API-003](../apis/API-003-descarga-desde-listado.md)).

## Historial de cambios

| Fecha | Cambio | Origen |
| ----- | ------ | ------ |
| 2026-11-27 | Añadidos los códigos propuestos `413` `LISTING_TOO_LARGE`, `422` `INVALID_LISTING_FILE` y `422` `LISTING_IDENTIFICATION_MISMATCH`, y `POST /v1/downloads/from-listing` en `JOB_IN_PROGRESS` | [US-015](../../../specs/changes/user-stories/US-015-descarga-desde-listado-subido/README.md) |
