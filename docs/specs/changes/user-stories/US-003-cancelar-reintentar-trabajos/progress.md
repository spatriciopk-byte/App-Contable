---
type: progress
work: US-003
status: Done
kind: user-story
created: "2026-11-17 11:18"
updated: "2026-11-17 12:50"
---
# Progreso

## US-003-cancelar-reintentar-trabajos: Cancelar y reintentar trabajos de descarga

## Unidades

### TK-001: Cancelación cooperativa de trabajos y parada del servidor

<!-- unit:id=TK-001 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 11:18
**Finalizado:** 2026-11-17 11:45
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/application/use_cases/cancel_download_job.py
~ src/sri_descargas/application/job_errors.py
~ src/sri_descargas/application/ports/job_scheduler.py
~ src/sri_descargas/application/use_cases/run_download_job.py
~ src/sri_descargas/infrastructure/background_job_executor.py
~ src/sri_descargas/infrastructure/simulation/simulated_job_runner.py
~ src/sri_descargas/interfaces/api/app.py
+ tests/unit/test_cancel_download_job.py
+ tests/unit/test_parada_servidor.py
~ tests/unit/job_fakes.py
~ tests/unit/test_run_download_job.py
~ tests/unit/test_simulated_job_runner.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX.
- La señal `CancelSignal` ya existía en el puerto `JobRunner` (US-002), por lo que IT-01 se resolvió extendiendo el puerto `JobScheduler` con `cancel` y `shutdown`.

**Decisiones adicionales:**
- La cancelación se pide por el puerto `JobScheduler` (`cancel(job_id)`, `shutdown()`), no por el runner, para cumplir AC-008.
- Si el ejecutor no atiende el trabajo (p. ej. nunca arrancó o excede `stop_timeout`), `CancelDownloadJob` lo deja `CANCELLED` directamente y `RunDownloadJob` no lo sobrescribe después.
- El fin por parada del servidor se registra con el log `INTERRUMPIDO` (la bitácora mensual aún no existe) y el trabajo queda `CANCELLED`; la parada se engancha con `lifespan` de FastAPI.

### TK-002: Caso de uso de reintento de claves FALTANTE

<!-- unit:id=TK-002 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 11:55
**Finalizado:** 2026-11-17 12:10
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/application/ports/key_state_repository.py
+ src/sri_descargas/application/use_cases/retry_missing_keys.py
+ src/sri_descargas/infrastructure/memory/in_memory_key_state_repository.py
~ src/sri_descargas/application/job_errors.py
~ src/sri_descargas/domain/download_job.py
+ tests/unit/test_retry_missing_keys.py
```

**Decisiones adicionales:**
- Se añadió el campo `keys_to_query` a `DownloadJob` para llevar las claves que consulta un `RETRY`.
- `RetryMissingKeys` construye el trabajo directamente (sin clave del SRI) en vez de invocar `CreateDownloadJob`, que exige validar una solicitud con clave; comparte el registro de turno único y el programador.
- El reintento usa el modo `FAILED_ONLY` y se permite sobre trabajos `COMPLETED`, `FAILED` o `CANCELLED`; sobre uno no terminado responde `JobInProgressError`.
- `KeyStateRepository` expone solo `missing_keys`; la implementación en memoria añade `record` para poblarla.

### TK-003: Endpoints DELETE y POST retry de trabajos de descarga

<!-- unit:id=TK-003 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 12:20
**Finalizado:** 2026-11-17 12:50
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
~ src/sri_descargas/interfaces/api/routers/downloads.py
~ src/sri_descargas/interfaces/api/app.py
~ src/sri_descargas/application/ports/key_state_repository.py
~ src/sri_descargas/application/use_cases/run_download_job.py
~ src/sri_descargas/infrastructure/simulation/simulated_job_runner.py
~ docs/manual-api/README.md
+ tests/integration/api/test_cancelar_trabajo.py
+ tests/integration/api/test_reintentar_trabajo.py
~ tests/unit/test_run_download_job.py
~ tests/unit/test_simulated_job_runner.py
```

**Decisiones adicionales:**
- `KeyStateRepository` suma `record` y `RunDownloadJob` guarda las claves sin descargar al terminar, para que un reintento tenga claves que consultar con el ejecutor simulado.
- El ejecutor simulado informa sus claves no procesadas como `MISSING` y, en un `RETRY`, no inicia sesión y consulta solo `keys_to_query`.
- El `202` del reintento siempre informa `status = QUEUED` (estado de aceptación), aunque el trabajo ya haya arrancado.
- El contrato técnico `API-001` ya describía ambos endpoints; no se modificó. Se actualizó el manual (disponibilidad y ejemplos).
- IT-04 (token Bearer) queda cubierta por las pruebas de integración de ambos endpoints y por la prueba `api/CR-001`.
