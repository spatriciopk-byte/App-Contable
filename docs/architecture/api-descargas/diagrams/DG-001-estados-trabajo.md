# DG-001: Estados del trabajo de descarga

**Tipo:** Estados

Responde qué valores puede tomar `status` de un [trabajo de descarga](../models/MD-002-trabajo-descarga.md) y qué
evento produce cada transición. Cubre los trabajos `DOWNLOAD`, `RETRY` y `LISTING`; no cubre los estados por clave
(`DESCARGADO`, `NO_AUTORIZADO`, `FALTANTE`, `INVÁLIDA`), que viven en la base local.

## Diagrama

```mermaid
stateDiagram-v2
  [*] --> QUEUED : POST /v1/downloads, POST .../from-listing o POST .../retry (202, con rango efectivo)
  QUEUED --> RUNNING : inicia la ejecución en segundo plano (fija started_at)
  QUEUED --> CANCELLED : DELETE
  RUNNING --> AWAITING_CAPTCHA : el portal muestra captcha (solo DOWNLOAD)
  AWAITING_CAPTCHA --> RUNNING : el contador resuelve el captcha
  AWAITING_CAPTCHA --> FAILED : 5 min sin resolver (CAPTCHA_TIMEOUT)
  AWAITING_CAPTCHA --> CANCELLED : DELETE
  RUNNING --> COMPLETED : rango efectivo recorrido y claves del modo con estado final
  RUNNING --> FAILED : SRI_CREDENTIALS_REJECTED, SRI_UNAVAILABLE, STORAGE_ERROR, INTERNAL_ERROR
  RUNNING --> CANCELLED : DELETE
  COMPLETED --> [*]
  FAILED --> [*]
  CANCELLED --> [*]
```

## Notas

- **Activos:** `QUEUED`, `RUNNING`, `AWAITING_CAPTCHA` — mientras exista uno, crear otro trabajo (descarga o reintento) responde `409` `JOB_IN_PROGRESS`, informativo: no crea ningún trabajo ni produce transición, y devuelve en `error.details.active_job` el avance del activo ([MD-006](../models/MD-006-error-api.md)). **Terminales:** `COMPLETED`, `FAILED`, `CANCELLED` — no admiten transiciones; `DELETE` responde `409` `JOB_ALREADY_FINISHED`.
- `COMPLETED` lleva `outcome` = `COMPLETED` o `COMPLETED_WITH_MISSING`; `FAILED` lleva `error` ([MD-006](../models/MD-006-error-api.md)); en los demás estados ambos son `null`.
- Un trabajo `RETRY` nunca entra en `AWAITING_CAPTCHA` ni falla con `SRI_CREDENTIALS_REJECTED` o `CAPTCHA_TIMEOUT`: no usa el portal.
- La detención del servidor no produce una transición observable: el trabajo desaparece de la memoria (ver [FL-001](../flows/FL-001-ciclo-vida-trabajo.md)).
- Una petición rechazada con `422` (p. ej. mes futuro, más de 12 meses o `download_mode` desconocido) no crea trabajo, así que no entra en este diagrama. Un `date_to` posterior a hoy dentro del mes en curso no se rechaza: se recorta a hoy y el trabajo nace en `QUEUED` con `effective_date_to` = hoy. En `RUNNING` el bot recorre el rango efectivo mes a mes y día a día y nunca procesa días posteriores al actual.
- Si al arrancar el servidor no puede crear o escribir en `<destino>` o en la carpeta de logs, no arranca y ningún trabajo llega a existir ([FL-001](../flows/FL-001-ciclo-vida-trabajo.md#arranque-del-servidor)). Un fallo de escritura durante la ejecución sí es la transición `RUNNING → FAILED` con `STORAGE_ERROR`.
- Un trabajo `LISTING` ([API-003](../apis/API-003-descarga-desde-listado.md)) tampoco entra en `AWAITING_CAPTCHA` ni falla con `SRI_CREDENTIALS_REJECTED` o `CAPTCHA_TIMEOUT`: no usa el portal. Un listado rechazado con `413` o `422` no crea trabajo.

## Historial de cambios

| Fecha | Cambio | Origen |
| ----- | ------ | ------ |
| 2026-11-27 | Añadido `POST /v1/downloads/from-listing` como origen de `QUEUED` y el trabajo `LISTING` en el alcance y las notas | [US-015](../../../specs/changes/user-stories/US-015-descarga-desde-listado-subido/README.md) |
