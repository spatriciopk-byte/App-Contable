# API-003: Descarga desde listado subido

Crea un [trabajo de descarga](../models/MD-002-trabajo-descarga.md) a partir del listado `.txt` que el contador ya
bajó del SRI, sin abrir el portal ni pedir la clave del SRI
([US-015](../../../specs/changes/user-stories/US-015-descarga-desde-listado-subido/README.md)). Comparte el prefijo
`/v1/downloads` con [API-001](API-001-trabajos-descarga.md): el trabajo creado se consulta, se cancela y se reintenta
con sus operaciones. No cubre otros formatos de entrada (CSV propio, Excel, JSON de claves) ni guardar el listado.

## Operaciones

| Ancla | Método y ruta | Operación | Descripción |
| ----- | ------------- | --------- | ----------- |
| [#post-downloads-from-listing](#post-downloads-from-listing) | `POST /v1/downloads/from-listing` | Crear trabajo desde un listado | Lee el listado subido, toma el cliente de `IDENTIFICACION_RECEPTOR` y encola la descarga de sus XML por el web service |

---

<a id="post-downloads-from-listing"></a>
### `POST /v1/downloads/from-listing` — Crear trabajo desde un listado

Recibe por `multipart/form-data` el listado tal como lo entrega el SRI, lo valida en memoria sin crear trabajo hasta
que es correcto y crea un trabajo `kind = LISTING` en `QUEUED` que descarga en segundo plano los XML de sus claves
con el caso de uso compartido `DownloadFromListing` (AC-001, AC-005 y AC-007 de US-015).

**Request**

| Parámetro | Ubicación | Tipo | Requerido | Descripción |
| --------- | --------- | ---- | --------- | ----------- |
| Authorization | header | string (`Bearer <token>`) | Sí | Token de la aplicación consumidora |
| Content-Type | header | `multipart/form-data; boundary=…` | Sí | Cualquier otro tipo de contenido → `422` `INVALID_PARAMETERS` |
| file | body (parte de archivo) | binario (listado `.txt` del SRI) | Sí | Texto separado por tabulaciones, en Latin-1, con el encabezado de 12 columnas de [`LISTING_COLUMNS`](../../../../src/sri_descargas/domain/voucher_listing.py) (ver reglas del archivo); tamaño máximo configurable, 5 MB por defecto. No se exige extensión ni `Content-Type` de la parte: se valida el contenido |
| download_mode | body (campo de formulario) | enum (string) | No | Mismos valores que en [MD-001](../models/MD-001-solicitud-descarga.md#modos-de-descarga): `PENDING` (por defecto), `FAILED_ONLY` o `ALL`; distingue mayúsculas |
| identification | body (campo de formulario) | string | No | Cédula de 10 dígitos o RUC de 13 terminado en `001`, con dígito verificador válido (misma regla de [MD-001](../models/MD-001-solicitud-descarga.md)). Si se envía, debe coincidir con la `IDENTIFICACION_RECEPTOR` del archivo |

Cualquier otro campo del formulario (p. ej. `sri_password`, `date_from`, `voucher_types`) → `422`
`INVALID_PARAMETERS`; una parte del formulario sin nombre se ignora (WI-010), igual que los campos desconocidos de [MD-001](../models/MD-001-solicitud-descarga.md).

```http
POST /v1/downloads/from-listing HTTP/1.1
Host: 127.0.0.1:8765
Authorization: Bearer <token>
Content-Type: multipart/form-data; boundary=----frontera

------frontera
Content-Disposition: form-data; name="file"; filename="listado-recibidos.txt"
Content-Type: text/plain

RUC_EMISOR	RAZON_SOCIAL_EMISOR	TIPO_COMPROBANTE	SERIE_COMPROBANTE	CLAVE_ACCESO	FECHA_AUTORIZACION	FECHA_EMISION	IDENTIFICACION_RECEPTOR	VALOR_SIN_IMPUESTOS	IVA	IMPORTE_TOTAL	NUMERO_DOCUMENTO_MODIFICADO
…filas del listado…
------frontera
Content-Disposition: form-data; name="download_mode"

PENDING
------frontera--
```

**Reglas del archivo** (lectura con `parse_listing` de
[`voucher_listing.py`](../../../../src/sri_descargas/domain/voucher_listing.py), la misma del listado del portal,
AC-002 y BR-01 de US-015):

- **Formato:** primera línea no vacía con las 12 columnas `RUC_EMISOR`, `RAZON_SOCIAL_EMISOR`, `TIPO_COMPROBANTE`, `SERIE_COMPROBANTE`, `CLAVE_ACCESO`, `FECHA_AUTORIZACION`, `FECHA_EMISION`, `IDENTIFICACION_RECEPTOR`, `VALOR_SIN_IMPUESTOS`, `IVA`, `IMPORTE_TOTAL`, `NUMERO_DOCUMENTO_MODIFICADO`, separadas por tabulaciones. Si falta alguna → `422` `INVALID_LISTING_FILE` con el mensaje que nombra las columnas faltantes. Un archivo vacío o sin encabezado también es `INVALID_LISTING_FILE`.
- **Claves:** cada fila con `CLAVE_ACCESO` se clasifica como en el trabajo de descarga actual: la clave inválida (49 dígitos y módulo 11) queda `INVÁLIDA` y no se consulta; la repetida se cuenta una sola vez; la válida se trata con el tipo y el mes de emisión que indica ella misma (BR-03). El archivo puede mezclar varios meses y tipos. Sin ninguna clave válida → `422` `INVALID_LISTING_FILE`.
- **Cliente:** se toma de `IDENTIFICACION_RECEPTOR` de las filas con clave (BR-02). Más de un valor distinto, una fila con clave y receptor vacío, o un receptor que no es cédula ni RUC válido → `422` `INVALID_LISTING_FILE`. Si se envió `identification` y no coincide con el receptor del archivo → `422` `LISTING_IDENTIFICATION_MISMATCH`.
- **Período del trabajo:** no se envía. `date_from` y `effective_date_from` = la fecha de emisión más antigua de las claves válidas; `date_to` y `effective_date_to` = la más reciente (la fecha sale de la propia clave). No hay recorte al día actual.
- **Tipos:** `voucher_types` del trabajo = los códigos de tipo distintos de las claves válidas, en orden ascendente.
- **Tamaño:** si el archivo supera el límite (5 MB por defecto, configurable al arrancar el servidor) → `413` `LISTING_TOO_LARGE`, sin leer el resto del contenido.

**Responses**

| Código | Condición | Cuerpo |
| ------ | --------- | ------ |
| 202 | Trabajo creado en `QUEUED` (`kind = LISTING`); cabecera `Location: /v1/downloads/{job_id}` | `{ "job_id": string (UUID v4), "status": "QUEUED", "effective_date_from": date, "effective_date_to": date }`, mismo esquema `CreateDownloadResponse` que [`POST /v1/downloads`](API-001-trabajos-descarga.md#post-downloads) |
| 401 | Sin token (`TOKEN_MISSING`) o token rechazado por `TokenValidator` (`TOKEN_INVALID`, `TOKEN_EXPIRED`, `TOKEN_REVOKED`, `SESSION_INVALID`, `SESSION_EXPIRED`) | [MD-006](../models/MD-006-error-api.md) |
| 403 | `INSUFFICIENT_PERMISSIONS` | [MD-006](../models/MD-006-error-api.md) |
| 413 | `LISTING_TOO_LARGE`: el archivo (o el cuerpo de la petición) supera el límite configurado; el mensaje indica el límite, no el tamaño recibido | [MD-006](../models/MD-006-error-api.md) |
| 422 | `INVALID_PARAMETERS`: cuerpo que no es `multipart/form-data`, falta la parte `file`, campo desconocido, `download_mode` desconocido o `identification` con formato o dígito verificador inválido | [MD-006](../models/MD-006-error-api.md) |
| 422 | `INVALID_LISTING_FILE`: archivo vacío o sin el encabezado de 12 columnas, sin ninguna clave válida, con más de una `IDENTIFICACION_RECEPTOR`, o con un receptor vacío o inválido; el mensaje explica el motivo (columnas faltantes, cantidad de receptores) sin repetir el contenido del archivo | [MD-006](../models/MD-006-error-api.md) |
| 422 | `LISTING_IDENTIFICATION_MISMATCH`: `identification` enviada no coincide con la `IDENTIFICACION_RECEPTOR` del archivo | [MD-006](../models/MD-006-error-api.md) |
| 409 | `JOB_IN_PROGRESS`: ya hay un trabajo en `QUEUED`, `RUNNING` o `AWAITING_CAPTCHA`; no se crea otro y `error.details.active_job` informa su avance, igual que en [`POST /v1/downloads`](API-001-trabajos-descarga.md#post-downloads) | [MD-006](../models/MD-006-error-api.md) con `details` |
| 500 | `INTERNAL_ERROR` | [MD-006](../models/MD-006-error-api.md) |

Respuesta `202` de un listado con claves emitidas entre el 3 de febrero y el 28 de marzo de 2026:

```json
{
  "job_id": "5d2a7c41-8e3b-4f6a-9c1d-0b7e2f4a6c58",
  "status": "QUEUED",
  "effective_date_from": "2026-02-03",
  "effective_date_to": "2026-03-28"
}
```

```json
{
  "error": {
    "code": "INVALID_LISTING_FILE",
    "message": "El listado no tiene las columnas esperadas del SRI; falta: IDENTIFICACION_RECEPTOR."
  }
}
```

```json
{
  "error": {
    "code": "INVALID_LISTING_FILE",
    "message": "El listado trae comprobantes de 2 receptores distintos; un trabajo procesa un solo cliente."
  }
}
```

```json
{
  "error": {
    "code": "LISTING_IDENTIFICATION_MISMATCH",
    "message": "La identificación enviada no coincide con la del receptor del listado (17xxxxxxxx001)."
  }
}
```

```json
{
  "error": {
    "code": "LISTING_TOO_LARGE",
    "message": "El listado supera el tamaño máximo permitido (5242880 bytes)."
  }
}
```

**Trabajo creado** (consultado con [`GET /v1/downloads/{job_id}`](API-001-trabajos-descarga.md#get-downloads-job-id)):
misma representación [MD-002](../models/MD-002-trabajo-descarga.md), con `kind = LISTING`, `retry_of = null`, el
período y los tipos derivados del archivo y el `download_mode` resuelto. El `progress.step` pasa de `WAITING` a
`DOWNLOADING_XML`, `GENERATING_OUTPUTS` y `FINISHED`; nunca entra en `LOGGING_IN` ni `FETCHING_LISTINGS`, ni el
trabajo en `AWAITING_CAPTCHA`. Su `summary` es el mismo resumen de conciliación que el de un `DOWNLOAD`
([MD-004](../models/MD-004-resumen-trabajo.md)), con `outside_requested_period = 0` porque el período sale de las
propias claves.

```json
{
  "job_id": "5d2a7c41-8e3b-4f6a-9c1d-0b7e2f4a6c58",
  "kind": "LISTING",
  "retry_of": null,
  "status": "RUNNING",
  "outcome": null,
  "date_from": "2026-02-03",
  "date_to": "2026-03-28",
  "effective_date_from": "2026-02-03",
  "effective_date_to": "2026-03-28",
  "voucher_types": ["01", "07"],
  "download_mode": "PENDING",
  "created_at": "2026-11-27T10:02:11-05:00",
  "started_at": "2026-11-27T10:02:11-05:00",
  "finished_at": null,
  "progress": {
    "step": "DOWNLOADING_XML",
    "message": "Descargando XML de 2026-02",
    "current_month": "2026-02",
    "current_day": "2026-02-17",
    "downloaded": 24,
    "total": 96,
    "remaining": 72,
    "percentage": 25,
    "elapsed_seconds": 41,
    "estimated_remaining_seconds": 123
  },
  "summary": null,
  "error": null
}
```

## Notas

- **Autenticación:** exige `Authorization: Bearer <token>`, validada por el puerto `TokenValidator`, igual que [API-001](API-001-trabajos-descarga.md) (estándar [`api/autenticacion-bearer`](../../../standards/api.md)); el token nunca se escribe en logs, bitácora ni respuestas.
- **Orden de comprobación:** tamaño por `Content-Length` (`413`, aunque falte el token) → token (`401`/`403`) → tamaño real del archivo (`413`) → campos del formulario (`422` `INVALID_PARAMETERS`) → contenido del archivo (`422` `INVALID_LISTING_FILE`) → coincidencia de `identification` (`422` `LISTING_IDENTIFICATION_MISMATCH`) → trabajo activo (`409`). Un listado inválido nunca ocupa el turno de un trabajo.
- **Un trabajo a la vez:** comparte el turno único con `POST /v1/downloads` y `POST /v1/downloads/{job_id}/retry`; la comprobación del trabajo activo y la creación del nuevo son atómicas, como en [API-001](API-001-trabajos-descarga.md).
- **Sin portal ni clave del SRI:** el trabajo solo usa el web service público de autorización; no abre Edge, no pide captcha y nunca falla con `SRI_CREDENTIALS_REJECTED` ni `CAPTCHA_TIMEOUT`. Sus errores de ejecución posibles son `SRI_UNAVAILABLE`, `STORAGE_ERROR` e `INTERNAL_ERROR` ([MD-006](../models/MD-006-error-api.md)).
- **Consulta, cancelación y reintento:** con las operaciones de [API-001](API-001-trabajos-descarga.md): [`GET`](API-001-trabajos-descarga.md#get-downloads-job-id) y [`DELETE /v1/downloads/{job_id}`](API-001-trabajos-descarga.md#delete-downloads-job-id), y [`POST /v1/downloads/{job_id}/retry`](API-001-trabajos-descarga.md#post-downloads-job-id-retry) sobre un trabajo `LISTING` terminado con claves `FALTANTE`, que crea un `RETRY` como con cualquier otro trabajo.
- **Reanudación sin duplicar:** el estado por clave de la base local se respeta igual que en un `DOWNLOAD`: subir dos veces el mismo listado con `PENDING` no vuelve a descargar las claves `DESCARGADO` (AC-006, BR-03 de US-015), salvo que el XML de la clave ya no exista o no sea válido en la carpeta de su mes: entonces se descarga de nuevo, en `PENDING` y en `ALL` (el estado por clave vive en memoria y el archivo puede haberse borrado; WI-009).
- **Privacidad (AC-008):** el archivo se lee en memoria y se descarta tras validarlo; no se guarda en disco ni en `<destino>`. El trabajo conserva solo las claves de acceso y la identificación del receptor (campo interno, como en [MD-002](../models/MD-002-trabajo-descarga.md)). La bitácora registra el inicio con la identificación parcialmente oculta, el nombre de la operación y los conteos (filas, válidas, inválidas, repetidas), nunca el contenido del listado ni el RUC completo; el mensaje de `LISTING_IDENTIFICATION_MISMATCH` muestra el receptor parcialmente oculto.
- **Límite de tamaño:** 5 MB (5 242 880 bytes) por defecto, configurable al arrancar el servidor, como el resto de la configuración por entorno ([ADR-010](../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md)); la variable es `SRI_DESCARGAS_LISTING_MAX_BYTES` (obligatoria en `.env.<ambiente>`, en bytes). El `413` se responde por el `Content-Length` del cuerpo antes de leerlo, traiga o no el token, y, para los envíos sin esa cabecera, por el tamaño real del archivo.
- **Ruta fija frente a `{job_id}`:** `from-listing` solo existe con `POST`; un `GET` o `DELETE` a `/v1/downloads/from-listing` cae en la ruta `{job_id}` y responde `404` `JOB_NOT_FOUND` (no es un UUID).
- **Documentación:** el [manual de uso](../../../manual-api/README.md) y el contrato OpenAPI en `/docs` (formulario con la parte `file`) se actualizan en el mismo cambio (AC-009 de US-015, [ADR-009](../../../adr/ADR-009-documentacion-de-la-api.md)).
- Ciclo de vida completo en [FL-001](../flows/FL-001-ciclo-vida-trabajo.md#descarga-desde-listado-subido).
