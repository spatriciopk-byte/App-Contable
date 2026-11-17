---
type: progress
work: US-004
status: Done
kind: user-story
created: "2026-11-17 12:22"
updated: "2026-11-17 13:25"
---
# Progreso

## US-004-bitacora-mensual-bot: Bitácora mensual del bot con capturas en errores

## Unidades

### TK-001: Evento de bitácora y puerto AuditLog

<!-- unit:id=TK-001 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 12:22
**Finalizado:** 2026-11-17 12:35
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/enums/audit_status_enum.py
+ src/sri_descargas/domain/enums/run_result_enum.py
+ src/sri_descargas/domain/audit_event.py
+ src/sri_descargas/application/ports/audit_log.py
+ tests/unit/test_audit_event.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX.

**Decisiones adicionales:**
- `AuditEvent` oculta el RUC en `__post_init__` (único punto, idempotente) y admite `step_number`/`step_name` nulos para los eventos de inicio y fin.
- `AuditLog.start_run` devuelve el id de ejecución; `record` y `finish_run` lo reciben (`finish_run` con `last_step` como texto `pNN nombre`).
- Los miembros de `AuditStatus` y `RunResult` van en inglés y su valor es la etiqueta en español del log.

### TK-002: Escritura mensual .log y .jsonl, retención y evento de fin

<!-- unit:id=TK-002 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 12:45
**Finalizado:** 2026-11-17 13:05
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/infrastructure/logging/__init__.py
+ src/sri_descargas/infrastructure/logging/monthly_audit_log.py
~ src/sri_descargas/domain/audit_event.py
~ src/sri_descargas/application/use_cases/run_download_job.py
~ src/sri_descargas/infrastructure/background_job_executor.py
~ src/sri_descargas/interfaces/api/app.py
+ tests/unit/test_monthly_audit_log.py
+ tests/unit/test_run_download_job_audit.py
~ tests/unit/test_audit_event.py
~ tests/unit/test_parada_servidor.py
~ tests/unit/job_fakes.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX.
- Si un hilo no se detiene dentro de `stop_timeout` al parar el servidor, su evento de fin no se escribe porque el hilo es demonio y termina con el proceso.

**Decisiones adicionales:**
- `AuditEvent` gana el campo opcional `result`, que solo lleva el evento de fin (necesario para el `.jsonl`).
- El resultado `INTERRUMPIDO` cubre tanto la cancelación por el usuario como la parada del servidor, y también cualquier abortamiento no controlado (`finally`).
- El último paso alcanzado se deriva del `ProgressStep` del trabajo (`pNN` = posición en el enum, p. ej. `p02 fetching-listings`); un trabajo que nunca salió de la espera informa "Ningún paso alcanzado".
- Un `OSError` al escribir la bitácora se registra con `logging` y no detiene el trabajo.
- La bitácora se crea en `create_app` solo si hay `settings` (o se inyecta `audit_log`).

### TK-003: Capturas de pantalla solo en errores y verificación de salida por la bitácora

<!-- unit:id=TK-003 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 13:10
**Finalizado:** 2026-11-17 13:25
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/application/ports/screenshot_capturer.py
~ src/sri_descargas/infrastructure/logging/monthly_audit_log.py
+ tests/unit/test_audit_screenshots.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX.
- `observability/CR-007` ya estaba activo en `scripts/arch/checks/observability.py` y `verify.py` lo da por PASS; no hizo falta modificarlo.
- `create_app` no inyecta aún un capturador: el adaptador con Playwright llega con US-005.

**Decisiones adicionales:**
- El puerto es `capture(destination: Path) -> None` y lanza una excepción si falla; la bitácora la captura y añade `(captura no disponible: <Tipo>)` al detalle del evento `ERROR`.
- La ruta de la captura en el evento es relativa a la carpeta del mes y con barra invertida (`capturas\<nombre>.png`), como en el estándar.
