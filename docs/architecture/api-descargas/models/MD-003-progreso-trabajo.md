# MD-003: Progreso del trabajo

Proyección en memoria del avance de un [trabajo de descarga](MD-002-trabajo-descarga.md): el paso en curso, el mes y
el día en proceso, el contador de claves, el porcentaje y los tiempos que exige FR-012 del
[SRS-001](../../../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md) (AC-006 de
[US-002](../../../specs/changes/user-stories/US-002-crear-consultar-trabajos-descarga/README.md)). Se devuelve siempre
dentro del campo `progress` del trabajo y, resumido, en `error.details.active_job` de un `409` `JOB_IN_PROGRESS`
([MD-006](MD-006-error-api.md)).

## Campos

| Campo | Tipo | Requerido | Descripción | Validaciones / restricciones |
| ----- | ---- | --------- | ----------- | ---------------------------- |
| step | enum | Sí | Paso en curso del trabajo | `WAITING` \| `LOGGING_IN` \| `FETCHING_LISTINGS` \| `DOWNLOADING_XML` \| `GENERATING_OUTPUTS` \| `FINISHED`. Avanza en ese orden; un `RETRY` salta `LOGGING_IN` y `FETCHING_LISTINGS` |
| message | string | Sí | Descripción del paso en español, para mostrar al contador | Sin la clave del SRI ni el token; si menciona la identificación, parcialmente oculta |
| current_month | string (`YYYY-MM`) \| null | Sí | Mes en proceso | Mes de `current_day`; `null` cuando `current_day` es `null` |
| current_day | string (date, `YYYY-MM-DD`) \| null | Sí | Día en proceso | En `FETCHING_LISTINGS`: día cuyo listado se consulta en el portal. En `DOWNLOADING_XML`: fecha de emisión de las claves que se consultan (ver Notas). Dentro del rango efectivo del trabajo; nunca posterior a `effective_date_to` ni a hoy. `null` en `WAITING`, `LOGGING_IN`, `GENERATING_OUTPUTS` y `FINISHED` |
| downloaded | integer | Sí | Claves que quedaron en `DESCARGADO` en este trabajo | ≥ 0; ≤ `total` cuando `total` no es `null` |
| total | integer \| null | Sí | Claves válidas que este trabajo debe consultar en el web service según su `download_mode` ([MD-001](MD-001-solicitud-descarga.md#modos-de-descarga)): sin estado o en `FALTANTE` (`PENDING`); `FALTANTE` o `NO_AUTORIZADO` (`FAILED_ONLY`); todas las válidas (`ALL`) | ≥ 0; `null` hasta conocer los listados (pasos `WAITING`, `LOGGING_IN`, `FETCHING_LISTINGS`); en un `RETRY`, el número de claves a reintentar desde el inicio |
| remaining | integer \| null | Sí | Claves faltantes por procesar en este trabajo | `total` − claves de este trabajo que ya alcanzaron un estado final (`DESCARGADO`, `NO_AUTORIZADO` o `FALTANTE`); ≥ 0; `null` mientras `total` es `null` |
| percentage | integer | Sí | Porcentaje de claves procesadas | 0 a 100; `floor((total − remaining) × 100 / total)`. `0` mientras `total` es `null`; `100` si `total = 0` una vez conocidos los listados; `100` en `FINISHED` de un trabajo `COMPLETED` |
| elapsed_seconds | integer \| null | Sí | Segundos transcurridos desde `started_at` del trabajo | ≥ 0; `null` mientras el trabajo no ha empezado (`QUEUED`). En un estado terminal queda fijo en `finished_at − started_at` (o `null` si se canceló en `QUEUED`) |
| estimated_remaining_seconds | integer \| null | Sí | Segundos estimados para terminar de procesar las claves | ≥ 0; `null` mientras no se puede estimar (ver [Cálculo de la estimación](#cálculo-de-la-estimación)); `0` en `FINISHED` |

```json
{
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
}
```

## Cálculo de la estimación

`estimated_remaining_seconds` se calcula con el **ritmo de claves por segundo del propio trabajo** en el paso
`DOWNLOADING_XML`, sin usar datos de ejecuciones anteriores:

1. Al entrar en `DOWNLOADING_XML` se toma la marca de tiempo `t0` (en memoria, no se expone).
2. `procesadas` = `total` − `remaining` (claves de este trabajo con estado final).
3. `ritmo` = `procesadas` / (`ahora` − `t0`), en claves por segundo.
4. `estimated_remaining_seconds` = `ceil(remaining / ritmo)`.

Es `null` en `WAITING`, `LOGGING_IN`, `FETCHING_LISTINGS` (aún no se conoce `total`), en `GENERATING_OUTPUTS` y
mientras en `DOWNLOADING_XML` se hayan procesado menos de 5 claves (ritmo poco fiable). Es `0` en `FINISHED`. La
estimación cubre solo la consulta de XML: no incluye la generación de RIDE y Excel ni los reintentos con espera
creciente que aún no han ocurrido (NFR-003), así que puede subir si el SRI se vuelve lento.

## Notas

- Correspondencia con el estado: `WAITING` ↔ `QUEUED`; mientras el trabajo está en `AWAITING_CAPTCHA` el `step` se mantiene en `LOGGING_IN` (o `FETCHING_LISTINGS` si el captcha aparece al consultar); en un estado terminal el `step` queda en `FINISHED`.
- **Mes y día en proceso:** el bot recorre el rango efectivo mes a mes y día a día, sin pasar del día actual (FR-003). En `DOWNLOADING_XML` las claves se consultan en orden de fecha de emisión; con varias consultas simultáneas (máximo 5, NFR-003), `current_day` es la fecha de emisión más antigua entre las claves en consulta.
- `total` cuenta solo las claves que este trabajo consulta: en `PENDING`, las ya `DESCARGADO`, `NO_AUTORIZADO` o `INVÁLIDA` de ejecuciones anteriores no se vuelven a pedir (FR-005, FR-011) y no entran en `total`; en `ALL` entran todas las válidas; las `INVÁLIDA` no entran en ningún modo. Todas aparecen en los totales del [resumen](MD-004-resumen-trabajo.md).
- `downloaded` cuenta solo `DESCARGADO`; `remaining` descuenta además las claves que terminaron en `NO_AUTORIZADO` o `FALTANTE`, por lo que al terminar un trabajo `COMPLETED` `remaining = 0` aunque `downloaded < total`.
- En un trabajo `FAILED` o `CANCELLED` los contadores y `percentage` quedan con el valor alcanzado al detenerse; `remaining` puede ser > 0.
- `elapsed_seconds` incluye el tiempo en `AWAITING_CAPTCHA`.
