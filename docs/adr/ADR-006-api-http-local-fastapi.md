---
id: ADR-006
status: Accepted
last_update: 2026-11-16
deciders: [Patricio (dueño del producto)]
tags: [api, http, fastapi, uvicorn, autenticacion, token, trabajos-asincronos]
supersedes: null
superseded_by: null
emits: [api/CR-001, api/CR-002, api/CR-003]
---

# ADR-006: API HTTP local con FastAPI para invocar el bot

## Contexto

El motor de descargas ([ADR-001](ADR-001-estrategia-obtencion-comprobantes-sri.md)) será usado por una
**aplicación aparte** (la futura app contable) y debe poder probarse también desde herramientas como
Postman. El SRS-001 asumía una interfaz de consola con credenciales ingresadas a mano; eso no sirve para
que otra aplicación lo invoque con parámetros de entrada y reciba estados de error controlados.

Restricciones: las credenciales del SRI nunca salen del equipo del cliente (LOPDP); la descarga dura
minutos y puede detenerse a esperar que una persona resuelva un captcha en Edge; solo se procesa un
cliente por ejecución (BR-01 del SRS-001); y la validación real del token llegará más adelante, por lo que
hoy debe aceptar cualquier token pero con los estados de error ya definidos.

## Decisión

El motor se expone como una **API HTTP local** en `src/sri_descargas/interfaces/api/` (capa de interfaz,
según [ADR-002](ADR-002-arquitectura-hexagonal.md)):

- **Tecnología:** FastAPI con uvicorn (gratuitos y de código abierto); documentación OpenAPI en `/docs`,
  importable en Postman.
- **Red:** el servidor escucha solo en `127.0.0.1`, para que las credenciales no viajen fuera del equipo; el puerto por defecto es `8765` y es configurable.
- **Autenticación:** cabecera `Authorization: Bearer <token>` validada mediante un puerto
  `TokenValidator`. La implementación inicial acepta cualquier token no vacío; la real se sustituye sin
  tocar los casos de uso.
- **Trabajos asíncronos:** `POST /v1/downloads` crea el trabajo y responde `202` con su `job_id`;
  `GET /v1/downloads/{job_id}` informa el estado (`QUEUED`, `RUNNING`, `AWAITING_CAPTCHA`, `COMPLETED`,
  `FAILED`, `CANCELLED`) y el resumen; `GET /health` informa versión y vida del servicio. Solo se ejecuta un trabajo a
  la vez; si hay uno en curso se responde `409`. `DELETE /v1/downloads/{job_id}` cancela un trabajo
  (estado `CANCELLED`) y `POST /v1/downloads/{job_id}/retry` reintenta solo las claves faltantes.
- **Configuración:** las carpetas de destino de los archivos y de logs, y el puerto, se configuran al
  arrancar el servidor (variables de entorno o argumentos); no se piden en la API.
- **Errores:** todos usan `{"error": {"code": "...", "message": "...", "details": {...}}}` (`details` es
  opcional; `JOB_IN_PROGRESS` lo usa para informar el avance del trabajo en curso) con el mensaje en español y el
  código en inglés. Catálogo: `TOKEN_MISSING`, `TOKEN_INVALID`, `TOKEN_EXPIRED`, `TOKEN_REVOKED`,
  `SESSION_INVALID`, `SESSION_EXPIRED` (401); `INSUFFICIENT_PERMISSIONS` (403); `INVALID_PARAMETERS` (422);
  `JOB_IN_PROGRESS`, `JOB_ALREADY_FINISHED` y `JOB_NOT_RETRYABLE` (409); `JOB_NOT_FOUND` y `ROUTE_NOT_FOUND` (404);
  `METHOD_NOT_ALLOWED` (405); `INTERNAL_ERROR` (500). Los errores de ejecución se informan en el campo `error` del trabajo `FAILED`:
  `SRI_CREDENTIALS_REJECTED`, `SRI_UNAVAILABLE`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR` e `INTERNAL_ERROR`.
- **Privacidad:** el token y la clave del SRI no se escriben en logs ni en respuestas; el RUC se muestra
  parcialmente oculto ([ADR-005](ADR-005-bitacora-trazabilidad-bot.md)).

## Alternativas consideradas

- **Línea de comandos con JSON:** más simple y sin puerto abierto, pero no se prueba desde Postman y
  complica el seguimiento de un trabajo largo con captcha.
- **Petición síncrona única:** descartada porque la descarga dura minutos y puede esperar al contador.

## Consecuencias

### Positivas
- Cualquier aplicación o Postman puede invocar el motor con un contrato OpenAPI explícito.
- Los estados de error del token y la sesión quedan definidos desde ahora.

### Negativas
- Se agregan dependencias (`fastapi`, `uvicorn`) y un proceso servidor que gestionar.
- El estado de los trabajos requiere manejo propio (un trabajo a la vez, consulta por `job_id`).

## Referencias

- [ADR-002: Arquitectura hexagonal](ADR-002-arquitectura-hexagonal.md)
- [Estándares de API](../standards/api.md)
- [SRS-001](../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- [ADR-010: Estructura por tipo de archivo y configuración por entorno](ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md) — modifica la regla de red: el host pasa a leerse de `SRI_DESCARGAS_HOST` en lugar de ser fijo en `127.0.0.1`.
