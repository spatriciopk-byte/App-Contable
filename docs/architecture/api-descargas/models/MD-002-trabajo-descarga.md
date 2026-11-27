# MD-002: Trabajo de descarga

Entidad **en memoria** (no persistida) que representa una descarga solicitada a la API para un cliente y un rango
de fechas, o el reintento de las claves `FALTANTE` de un trabajo anterior. Es también la representación que devuelven
[`GET /v1/downloads/{job_id}`](../apis/API-001-trabajos-descarga.md#get-downloads-job-id) y
[`DELETE /v1/downloads/{job_id}`](../apis/API-001-trabajos-descarga.md#delete-downloads-job-id). Se pierde al
reiniciar el servidor; el estado por clave sí persiste en la base local y permite reanudar (sección 9 del SRS-001).

## Campos

| Campo | Tipo | Requerido | Descripción | Validaciones / restricciones |
| ----- | ---- | --------- | ----------- | ---------------------------- |
| job_id | string (UUID v4) | Sí | Identificador del trabajo | Generado por el servidor al crearlo; inmutable |
| kind | enum | Sí | Origen del trabajo | `DOWNLOAD` (creado por `POST /v1/downloads`) \| `RETRY` (creado por `POST /v1/downloads/{job_id}/retry`) \| `LISTING` (creado por [`POST /v1/downloads/from-listing`](../apis/API-003-descarga-desde-listado.md#post-downloads-from-listing); propuesto por US-015, pendiente de confirmar) |
| retry_of | string (UUID v4) \| null | Sí | Trabajo cuyas claves `FALTANTE` reintenta | `null` si `kind` ∈ `DOWNLOAD`, `LISTING`; requerido si `kind = RETRY` |
| status | enum | Sí | Estado del trabajo | `QUEUED` \| `RUNNING` \| `AWAITING_CAPTCHA` \| `COMPLETED` \| `FAILED` \| `CANCELLED`. Transiciones en [DG-001](../diagrams/DG-001-estados-trabajo.md) |
| outcome | enum \| null | Sí | Resultado de un trabajo completado | `COMPLETED` (todas las claves válidas en `DESCARGADO` o `NO_AUTORIZADO`) \| `COMPLETED_WITH_MISSING` (quedan claves `FALTANTE`). Solo si `status = COMPLETED`; `null` en cualquier otro estado |
| date_from | string (date, `YYYY-MM-DD`) | Sí | Primer día solicitado | Copiado de [MD-001](MD-001-solicitud-descarga.md); en un `RETRY`, el del trabajo original |
| date_to | string (date, `YYYY-MM-DD`) | Sí | Último día solicitado, tal como llegó (antes del recorte) | Igual que `date_from` |
| effective_date_from | string (date, `YYYY-MM-DD`) | Sí | Primer día que el trabajo procesa | = `date_from` ([Reglas del período](MD-001-solicitud-descarga.md#reglas-del-período)) |
| effective_date_to | string (date, `YYYY-MM-DD`) | Sí | Último día que el trabajo procesa | = `min(date_to, hoy)` con hoy fijado al aceptar la solicitud; ≠ `date_to` solo si se recortó al día actual (AC-014 de US-002). No cambia aunque el trabajo siga corriendo después de medianoche |
| voucher_types | string[] | Sí | Tipos de comprobante seleccionados | Tal como llegaron en la solicitud (obligatorios, sin valor por defecto); en un `RETRY`, los del trabajo original |
| download_mode | enum | Sí | Modo de descarga usado (FR-026, AC-016 de US-002) | `PENDING` \| `FAILED_ONLY` \| `ALL`; ya resuelto (`PENDING` si se omitió en la solicitud). En un `RETRY`, el del trabajo original, solo informativo: el reintento consulta siempre las claves `FALTANTE` del original ([MD-001](MD-001-solicitud-descarga.md#modos-de-descarga)) |
| created_at | datetime (ISO 8601 con zona horaria local) | Sí | Momento en que se aceptó el trabajo | — |
| started_at | datetime (ISO 8601 con zona horaria local) \| null | Sí | Hora de inicio: momento en que el trabajo pasó a `RUNNING` | `null` mientras `status = QUEUED` (y si se canceló en `QUEUED`); base de `progress.elapsed_seconds` |
| finished_at | datetime (ISO 8601 con zona horaria local) \| null | Sí | Momento en que el trabajo llegó a un estado terminal | `null` mientras `status` ∈ `QUEUED`, `RUNNING`, `AWAITING_CAPTCHA` |
| progress | [MD-003](MD-003-progreso-trabajo.md) | Sí | Paso en curso y avance de la descarga (1—1) | Siempre presente |
| summary | [MD-004](MD-004-resumen-trabajo.md) \| null | Sí | Resumen de conciliación (1—1) | Presente cuando `status` es terminal (`COMPLETED`, `FAILED`, `CANCELLED`) con lo procesado hasta ese momento; `null` en los demás estados |
| error | [MD-006](MD-006-error-api.md) (objeto `error`) \| null | Sí | Error de ejecución del trabajo | Requerido si `status = FAILED`, con `code` ∈ `SRI_CREDENTIALS_REJECTED`, `SRI_UNAVAILABLE`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR`, `INTERNAL_ERROR`; `null` en cualquier otro estado |

Campos **internos** del trabajo, que existen en memoria pero **nunca** se devuelven en una respuesta:

| Campo | Tipo | Descripción | Restricciones |
| ----- | ---- | ----------- | ------------- |
| identification | string | Identificación del cliente (de [MD-001](MD-001-solicitud-descarga.md)) | Se conserva para un reintento; en la bitácora y en `error.details.active_job` de un `409` ([MD-006](MD-006-error-api.md)) solo aparece parcialmente oculta |
| sri_password | string (secreto) | Clave del SRI (de [MD-001](MD-001-solicitud-descarga.md)) | Solo en un `DOWNLOAD`; se descarta al llegar a un estado terminal; nunca en disco, logs ni respuestas (NFR-004) |
| downloading_started_at | datetime | Momento en que el trabajo entró en `progress.step = DOWNLOADING_XML` | Base del ritmo de claves por segundo de `progress.estimated_remaining_seconds` ([MD-003](MD-003-progreso-trabajo.md#cálculo-de-la-estimación)) |
| retry_keys | string[] | Claves de acceso `FALTANTE` que consulta un `RETRY` | Solo si `kind = RETRY`; las claves `FALTANTE` del trabajo original al momento de crear el reintento |

```json
{
  "job_id": "3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
  "kind": "DOWNLOAD",
  "retry_of": null,
  "status": "RUNNING",
  "outcome": null,
  "date_from": "2026-01-01",
  "date_to": "2026-11-30",
  "effective_date_from": "2026-01-01",
  "effective_date_to": "2026-11-16",
  "voucher_types": ["01", "04", "07"],
  "download_mode": "PENDING",
  "created_at": "2026-11-16T09:12:04-05:00",
  "started_at": "2026-11-16T09:12:05-05:00",
  "finished_at": null,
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

## Relaciones de Trabajo de descarga

```mermaid
erDiagram
  TrabajoDescarga ||--|| Progreso : informa
  TrabajoDescarga ||--o| Resumen : "concluye con"
  Resumen ||--o{ ClaveNoDescargada : lista
  TrabajoDescarga ||--o| Error : "falla con"
  TrabajoDescarga |o--o{ TrabajoDescarga : "reintentado por"
```

- 1—1 `Progreso` ([MD-003](MD-003-progreso-trabajo.md)) vía `progress` — vive y muere con el trabajo.
- 1—0..1 `Resumen` ([MD-004](MD-004-resumen-trabajo.md)) vía `summary`, que a su vez lista 0..N `Clave no descargada` ([MD-005](MD-005-clave-no-descargada.md)).
- 1—0..1 `Error` ([MD-006](MD-006-error-api.md)) vía `error`, solo en `FAILED`.
- 0..1—N `Trabajo de descarga` vía `retry_of`, opcional — un trabajo puede tener varios reintentos sucesivos; sin borrado (todo se pierde junto al reiniciar el servidor).

## Notas

- **Un solo trabajo activo a la vez** (BR-01): mientras exista uno en `QUEUED`, `RUNNING` o `AWAITING_CAPTCHA`, crear otro (descarga o reintento) responde `409` `JOB_IN_PROGRESS` con el avance del trabajo activo en `error.details.active_job` ([MD-006](MD-006-error-api.md)). Ciclo de vida completo en [FL-001](../flows/FL-001-ciclo-vida-trabajo.md).
- **Rango efectivo:** el bot recorre de `effective_date_from` a `effective_date_to`, mes a mes y día a día, sin pasar del día actual (FR-003, BR-03). `date_from`/`date_to` conservan lo pedido para que el consumidor vea si hubo recorte.
- **Carpetas de salida:** el trabajo no guarda `<destino>` ni la carpeta de logs: son configuración del servidor fijada al arrancar ([MD-001](MD-001-solicitud-descarga.md#carpetas-de-salida-y-de-logs-fuera-de-la-solicitud)); un reintento usa la misma configuración del servidor en marcha.
- Correspondencia con el resultado de la ejecución que registra la bitácora (sección 1.3 del SRS-001): `COMPLETED` + `outcome = COMPLETED` → `COMPLETADO`; `COMPLETED` + `outcome = COMPLETED_WITH_MISSING` → `COMPLETADO_CON_FALTANTES`; `FAILED` → `FALLIDO`; `CANCELLED` → `INTERRUMPIDO`.
- Un trabajo `RETRY` nunca pasa por `AWAITING_CAPTCHA`: no inicia sesión en el portal ni requiere la clave del SRI (FR-025).
- La representación del trabajo no expone la identificación del cliente: la aplicación consumidora ya la conoce. Las rutas de salida del resumen sí la contienen completa, por decisión del usuario (excepción del estándar [`api/sin-secretos-en-logs`](../../../standards/api.md): la respuesta va solo al llamador local). En el `409` `JOB_IN_PROGRESS` la identificación del trabajo activo se devuelve parcialmente oculta ([MD-006](MD-006-error-api.md)).
- Un trabajo `LISTING` (propuesto, [API-003](../apis/API-003-descarga-desde-listado.md)) no nace de [MD-001](MD-001-solicitud-descarga.md): `date_from`/`effective_date_from` y `date_to`/`effective_date_to` son la fecha de emisión más antigua y la más reciente de las claves válidas del listado subido (sin recorte), `voucher_types` son los tipos presentes, la identificación interna es la `IDENTIFICACION_RECEPTOR` del archivo y no hay `sri_password`. Como el `RETRY`, nunca pasa por `AWAITING_CAPTCHA`.

## Historial de cambios

| Fecha | Cambio | Origen |
| ----- | ------ | ------ |
| 2026-11-27 | Añadido el valor propuesto `LISTING` de `kind` y su origen de período, tipos e identificación | [US-015](../../../specs/changes/user-stories/US-015-descarga-desde-listado-subido/README.md) |
