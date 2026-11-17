---
type: progress
work: US-004
status: In Progress
kind: user-story
created: "2026-11-17 12:22"
updated: "2026-11-17 12:35"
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

<!-- unit:id=TK-002 · status=Pending -->
**Estado:** Pending

### TK-003: Capturas de pantalla solo en errores y verificación de salida por la bitácora

<!-- unit:id=TK-003 · status=Pending -->
**Estado:** Pending
