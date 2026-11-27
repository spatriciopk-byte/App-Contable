---
type: progress
work: US-015-descarga-desde-listado-subido
status: Done
kind: user-story
created: "2026-11-27 12:00"
updated: "2026-11-27 16:10"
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

<!-- unit:id=TK-004 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-27 14:30
**Finalizado:** 2026-11-27 15:30
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/interfaces/api/listing_size_limit.py
~ src/sri_descargas/interfaces/api/routers/downloads.py
~ src/sri_descargas/interfaces/api/app.py
~ src/sri_descargas/interfaces/api/errors.py
~ src/sri_descargas/domain/enums/error_code_enum.py
~ src/sri_descargas/infrastructure/config/app_settings.py
~ pyproject.toml
~ requirements.txt
~ requirements-dev.txt
~ .env.dev
~ .env.qa
~ .env.prod
~ docs/manual-api/README.md
+ tests/integration/api/test_from_listing.py
~ tests/integration/api/api_inspection.py
~ tests/integration/api/test_arranque_servidor.py
~ tests/integration/api/test_configuracion_documentada.py
~ tests/unit/test_api_errors.py
~ tests/unit/test_app_settings.py
~ tests/unit/test_config_repository_rules.py
~ tests/unit/test_job_runner_selection.py
~ tests/unit/test_parada_servidor.py
```

**Notas:**
- Se instaló `python-multipart` 0.0.34 (confirmado por el usuario) y se declaró en `pyproject.toml`, `requirements.txt` y `requirements-dev.txt`.
- IT-06 (bitácora): no se añadió un paso nuevo; `RunDownloadJob` ya abre la ejecución con la identificación y `DownloadFromListing` registra los pasos `descarga-xml` y `conciliacion` solo con conteos; el contenido del listado nunca llega a la bitácora.

**Decisiones adicionales:**
- `listing_max_bytes` es una variable obligatoria (`SRI_DESCARGAS_LISTING_MAX_BYTES`) definida en `.env.dev`, `.env.qa` y `.env.prod` con 5242880 bytes, porque la regla WI-003/TC-028 (ADR-010) prohíbe valores por defecto en `AppSettings`. Sin `settings` (solo pruebas) la API usa `DEFAULT_LISTING_MAX_BYTES`.
- El `413` se responde en dos puntos: un middleware ASGI por `Content-Length` (solo si la petición trae `Authorization`, para que sin token se responda `401`) y, al leer el archivo, por tamaño real. No valida el token antes del `413` por `Content-Length`.
- Los campos desconocidos del formulario se rechazan con `422 INVALID_PARAMETERS` revisando `request.form()` (FastAPI ignora los extras por defecto).
- La sección 6.6 del manual y las filas de disponibilidad, configuración, `kind` y errores se escribieron aquí porque las pruebas CR-004, CR-005 y CR-006 exigen la documentación junto al endpoint; TK-005 las revisa y completa.
- `api_inspection.py` ahora acepta cuerpos `multipart/form-data` al exigir modelo y ejemplo en OpenAPI.

### TK-005: Documentación de la API y prueba de integración

<!-- unit:id=TK-005 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-27 15:40
**Finalizado:** 2026-11-27 16:10
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ tests/integration/api/test_descarga_desde_listado.py
~ docs/architecture/api-descargas/README.md
~ docs/architecture/api-descargas/apis/API-003-descarga-desde-listado.md
~ docs/architecture/api-descargas/models/MD-002-trabajo-descarga.md
~ docs/architecture/api-descargas/models/MD-006-error-api.md
```

**Notas:**
- El manual (sección 6.6), la tabla de disponibilidad, la configuración, `kind` y los errores ya se habían escrito en TK-004 por las pruebas guardianas CR-004, CR-005 y CR-006; aquí se verificaron.
- El OpenAPI generado trae la ruta con su formulario `multipart`, ejemplo y los códigos 202, 401, 403, 409, 413, 422 y 500.
- La prueba de punta a punta usa el listado ficticio grabado del SRI sin cambiar su estructura (solo se sustituye el receptor ficticio por uno válido).

**Decisiones adicionales:**
- Los documentos de arquitectura dejan de marcar como «propuestos» los códigos de error, el valor `LISTING` y el límite de tamaño, y fijan el nombre de la variable `SRI_DESCARGAS_LISTING_MAX_BYTES`.
