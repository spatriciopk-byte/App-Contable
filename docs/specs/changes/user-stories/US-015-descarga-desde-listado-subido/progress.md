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

<!-- unit:id=TK-002 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-27 13:20
**Finalizado:** 2026-11-27 13:45
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
~ src/sri_descargas/domain/enums/job_kind_enum.py
~ src/sri_descargas/domain/download_job.py
~ src/sri_descargas/infrastructure/real_job_runner.py
~ src/sri_descargas/infrastructure/simulation/simulated_job_runner.py
~ tests/unit/test_download_job.py
~ tests/unit/test_real_job_runner.py
~ tests/unit/test_simulated_job_runner.py
~ tests/unit/real_runner_support.py
```

**Decisiones adicionales:**
- `DownloadJob` expone `uses_portal` (falso para `RETRY` y `LISTING`) y los ejecutores lo consultan en lugar de comparar el tipo, sin cadenas de `if` por tipo.
- El trabajo `LISTING` reutiliza `keys_to_query` para sus claves válidas y suma `invalid_keys` para las inválidas.
- Un trabajo `LISTING` pasa por `select_keys` con su `download_mode`; el `RETRY` sigue consultando exactamente sus claves.

### TK-003: Caso de uso CreateDownloadFromListing

<!-- unit:id=TK-003 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-27 13:50
**Finalizado:** 2026-11-27 14:20
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/application/use_cases/create_download_from_listing.py
~ src/sri_descargas/domain/voucher_listing.py
~ src/sri_descargas/domain/job_errors.py
~ src/sri_descargas/domain/download_request.py
~ src/sri_descargas/domain/enums/error_code_enum.py
~ src/sri_descargas/interfaces/api/errors.py
~ docs/manual-api/README.md
+ tests/unit/test_create_download_from_listing.py
+ tests/unit/test_listing_recipients.py
~ tests/unit/listing_support.py
~ tests/unit/test_api_errors.py
```

**Decisiones adicionales:**
- Los códigos `INVALID_LISTING_FILE` y `LISTING_IDENTIFICATION_MISMATCH` se añadieron al catálogo, al registro de errores de la API y a la tabla de errores del manual porque las pruebas de catálogo (api/CR-005) exigen que todo código figure en el manual; `LISTING_TOO_LARGE` queda para TK-004.
- La validación de `download_mode` se expuso como `resolve_download_mode` en `download_request.py` para no duplicarla.
- Un archivo sin ninguna clave válida o vacío se rechaza con `INVALID_LISTING_FILE` (propuesta 4 de `API-003`).

### TK-004: Endpoint POST /v1/downloads/from-listing

<!-- unit:id=TK-004 · status=Pending -->
**Estado:** Pending

### TK-005: Documentación de la API y prueba de integración

<!-- unit:id=TK-005 · status=Pending -->
**Estado:** Pending
