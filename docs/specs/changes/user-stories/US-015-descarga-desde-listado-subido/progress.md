---
type: progress
work: US-015-descarga-desde-listado-subido
status: In Progress
kind: user-story
created: "2026-11-27 12:00"
updated: "2026-11-27 12:30"
---
# Progreso

## US-015-descarga-desde-listado-subido: Descarga de XML desde un listado del SRI subido

## Unidades

### TK-001: Servicio compartido DownloadFromListing

<!-- unit:id=TK-001 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-27 12:30
**Finalizado:** 2026-11-27 13:10
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/application/use_cases/download_from_listing.py
~ src/sri_descargas/infrastructure/real_job_runner.py
~ src/sri_descargas/infrastructure/real_runner_factory.py
+ tests/unit/test_download_from_listing.py
~ tests/unit/real_runner_support.py
~ tests/unit/test_real_job_runner_shutdown.py
```

**Notas:**
- Sin cambios de comportamiento: las 20+ pruebas de `test_real_job_runner.py` pasan sin modificarse.

**Decisiones adicionales:**
- `RealJobRunner` ahora recibe `DownloadFromListing` en lugar de `download`, `key_states` y `layout`; el servicio recibe `OutputLayout.month_directory` como función para no importar infraestructura.
- La selección del reintento (`kind is RETRY`) se movió tal cual al servicio; el alias `StepRecorder` se redefinió en la capa de aplicación para no importar de infraestructura.
- La prueba de apagado accedía a `runner._download`; ahora usa `harness.download`.

### TK-002: Trabajo LISTING sin portal

<!-- unit:id=TK-002 · status=Pending -->
**Estado:** Pending

### TK-003: Caso de uso CreateDownloadFromListing

<!-- unit:id=TK-003 · status=Pending -->
**Estado:** Pending

### TK-004: Endpoint POST /v1/downloads/from-listing

<!-- unit:id=TK-004 · status=Pending -->
**Estado:** Pending

### TK-005: Documentación de la API y prueba de integración

<!-- unit:id=TK-005 · status=Pending -->
**Estado:** Pending
