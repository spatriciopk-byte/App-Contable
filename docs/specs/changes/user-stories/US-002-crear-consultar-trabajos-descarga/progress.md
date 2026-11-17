---
type: progress
work: US-002
status: In Progress
kind: user-story
created: "2026-11-16 18:51"
updated: "2026-11-16 19:10"
---
# Progreso

## US-002-crear-consultar-trabajos-descarga: Crear y consultar trabajos de descarga

## Unidades

### TK-001: Dominio del trabajo de descarga, puerto JobRunner y registro en memoria

<!-- unit:id=TK-001 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 18:51
**Finalizado:** 2026-11-16 18:53
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/enums/job_status_enum.py
+ src/sri_descargas/domain/enums/job_outcome_enum.py
+ src/sri_descargas/domain/enums/job_kind_enum.py
+ src/sri_descargas/domain/enums/progress_step_enum.py
+ src/sri_descargas/domain/enums/download_mode_enum.py
+ src/sri_descargas/domain/enums/key_final_status_enum.py
+ src/sri_descargas/domain/job_models.py
+ src/sri_descargas/domain/job_errors.py
+ src/sri_descargas/domain/download_job.py
+ src/sri_descargas/application/ports/clock.py
+ src/sri_descargas/application/ports/job_repository.py
+ src/sri_descargas/application/ports/job_runner.py
+ src/sri_descargas/infrastructure/memory/__init__.py
+ src/sri_descargas/infrastructure/memory/in_memory_job_repository.py
+ src/sri_descargas/infrastructure/system_clock.py
+ tests/unit/test_download_job.py
+ tests/unit/test_in_memory_job_repository.py
```

**Notas:**
- 47 pruebas unitarias nuevas en verde; Ruff, mypy, import-linter y `scripts/arch/verify.py` en verde.

**Decisiones adicionales:**
- Los enums (`JobStatus`, `JobOutcome`, `JobKind`, `ProgressStep`, `DownloadMode`, `KeyFinalStatus`) van en `domain/enums/*_enum.py` por el estándar de arquitectura (CR-007), no dentro de `job_models.py` como indicaba el plan.
- `DownloadMode` se define aquí porque el trabajo lo necesita; TK-002 lo reutiliza.
- `DownloadJob` guarda `voucher_types` como códigos de texto; `VoucherType` llega con TK-002.
- `JobRepository.register_if_idle` devuelve `None` si registró el trabajo, o el trabajo activo si el turno estaba ocupado.
- `JobRunner.run` devuelve el `JobSummary`; el resultado (`outcome`) se deduce de las claves faltantes y un fallo se informa con `JobFailedError`.
- `ProgressReporter` incluye `awaiting_captcha` y `captcha_resolved` además de `report`, para que el ejecutor informe el captcha sin tocar el trabajo.

### TK-002: Validación de la solicitud: identificación, período, tipos y modo

<!-- unit:id=TK-002 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 18:54
**Implementador:** Patricio / Claude / claude-sonnet-5-5
**Finalizado:** 2026-11-16 18:56

**Archivos:**
```
+ src/sri_descargas/domain/enums/voucher_type_enum.py
+ src/sri_descargas/domain/identification.py
+ src/sri_descargas/domain/download_period.py
+ src/sri_descargas/domain/download_request.py
~ src/sri_descargas/domain/job_errors.py
+ tests/unit/test_identification.py
+ tests/unit/test_download_period.py
+ tests/unit/test_download_request.py
```

**Notas:**
- 67 pruebas unitarias nuevas en verde; Ruff, mypy, import-linter y `scripts/arch/verify.py` en verde.
- La validación de provincia de la cédula no se implementó: ni la historia ni MD-001 la piden.

**Decisiones adicionales:**
- `VoucherType` va en `domain/enums/voucher_type_enum.py` (estándar CR-007), no en un `voucher_type.py` como indicaba el plan; `DownloadMode` ya existía por TK-001.
- La regla por tipo de contribuyente se registra por el tercer dígito en una tabla (`_RULES_BY_THIRD_DIGIT`), sin cadena de `if`.
- Un RUC de sociedad pública exige terminar en `001` (los últimos tres de `0001`), como indica el criterio AC-002.
- `InvalidDownloadRequestError` vive en `domain/job_errors.py` y reúne todas las razones; ninguna incluye la clave ni la identificación.

### TK-003: Configuración de arranque: carpetas de destino y de logs

<!-- unit:id=TK-003 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 18:59
**Implementador:** Patricio / Claude / claude-sonnet-5-5
**Finalizado:** 2026-11-16 19:01

**Archivos:**
```
~ .env.dev
~ .env.qa
~ .env.prod
~ src/sri_descargas/__main__.py
~ src/sri_descargas/infrastructure/config/app_settings.py
+ src/sri_descargas/infrastructure/filesystem/__init__.py
+ src/sri_descargas/infrastructure/filesystem/output_layout.py
+ src/sri_descargas/infrastructure/filesystem/writable_directory.py
~ docs/manual-api/README.md
+ tests/unit/test_output_layout.py
+ tests/unit/test_writable_directory.py
~ tests/unit/test_app_settings.py
~ tests/unit/test_main.py
~ tests/unit/test_config_repository_rules.py
+ tests/integration/test_arranque_carpetas.py
~ tests/integration/api/test_arranque_servidor.py
~ tests/integration/api/test_configuracion_documentada.py
```

**Notas:**
- 195 pruebas de los archivos afectados en verde (unitarias e integración); Ruff, mypy, import-linter y `scripts/arch/verify.py` en verde.
- Tras la TK-003, `main` crea las carpetas configuradas: las pruebas de `test_main` las dirigen a `tmp_path` para no tocar Documentos del usuario.

**Decisiones adicionales:**
- La tarea se replanificó antes de implementarla (`ServerSettings` ya no existía); el plan actualizado vive en `TK-003`.
- Los valores por defecto de las carpetas están en `.env.<ambiente>` (`~\Documents\AppContable` y `%LOCALAPPDATA%\AppContable\logs`), no en el código, por el estándar de dependencias y entorno.
- `OutputLayout` solo acepta identificaciones numéricas y meses `AAAA-MM`: así una ruta no puede salir de la carpeta de destino.
- La comprobación de carpetas corre en `main` después de cargar la lista blanca y antes de `run_server`.

### TK-004: Casos de uso crear y consultar trabajo de descarga

<!-- unit:id=TK-004 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 19:02
**Implementador:** Patricio / Claude / claude-sonnet-5-5
**Finalizado:** 2026-11-16 19:05

**Archivos:**
```
~ src/sri_descargas/domain/download_job.py
~ src/sri_descargas/domain/identification.py
+ src/sri_descargas/domain/progress_estimator.py
+ src/sri_descargas/application/job_snapshot.py
+ src/sri_descargas/application/job_errors.py
+ src/sri_descargas/application/ports/job_scheduler.py
+ src/sri_descargas/application/use_cases/create_download_job.py
+ src/sri_descargas/application/use_cases/get_download_job.py
+ src/sri_descargas/application/use_cases/run_download_job.py
+ src/sri_descargas/infrastructure/background_job_executor.py
+ tests/unit/job_fakes.py
+ tests/unit/test_progress_estimator.py
+ tests/unit/test_create_download_job.py
+ tests/unit/test_get_download_job.py
+ tests/unit/test_run_download_job.py
+ tests/unit/test_background_job_executor.py
~ tests/unit/test_identification.py
```

**Notas:**
- 124 pruebas de los archivos afectados en verde; cobertura 100 % en lo nuevo; Ruff, mypy, import-linter y `scripts/arch/verify.py` en verde.
- El `409` y el `404` los lanzan los casos de uso como `JobInProgressError` y `JobNotFoundError`; su traducción a HTTP es de TK-005.

**Decisiones adicionales:**
- Se agregó el puerto `JobScheduler` (no estaba en el plan) para que `CreateDownloadJob` entregue el trabajo sin conocer hilos; `BackgroundJobExecutor` lo implementa en infraestructura.
- La ejecución vive en el caso de uso `RunDownloadJob` (aplicación), que el ejecutor en segundo plano solo lanza en un hilo; así la lógica de estados finales se prueba sin hilos.
- `DownloadJob` guarda `downloading_started_at` (campo interno de MD-002) para la estimación.
- Un error inesperado del ejecutor deja `FAILED` con `INTERNAL_ERROR` y un mensaje fijo; el log solo registra el tipo del error, nunca su texto, que podría contener la clave.
- `mask_identification` (2 primeros y 3 últimos dígitos) se agregó a `domain/identification.py` para el `409`; la bitácora la reutilizará.
- Pruebas comparten dobles en `tests/unit/job_fakes.py` (reloj fijo, ejecutor simulado y programador).

### TK-005: Endpoints POST y GET /v1/downloads con ejecutor simulado

<!-- unit:id=TK-005 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 19:06
**Implementador:** Patricio / Claude / claude-sonnet-5-5
**Finalizado:** 2026-11-16 19:09

**Archivos:**
```
~ src/sri_descargas/domain/job_models.py
~ src/sri_descargas/interfaces/api/app.py
+ src/sri_descargas/interfaces/api/schemas/__init__.py
+ src/sri_descargas/interfaces/api/schemas/downloads.py
+ src/sri_descargas/interfaces/api/routers/downloads.py
+ src/sri_descargas/infrastructure/simulation/__init__.py
+ src/sri_descargas/infrastructure/simulation/simulated_job_runner.py
~ docs/manual-api/README.md
+ tests/unit/test_simulated_job_runner.py
+ tests/integration/api/downloads_support.py
+ tests/integration/api/test_crear_trabajo.py
+ tests/integration/api/test_consultar_trabajo.py
```

**Notas:**
- Pruebas de `tests/integration` y del ejecutor simulado en verde (incluidas las verificaciones api/CR-001 a CR-006 del estándar de API, que descubren los endpoints nuevos sin editarse); Ruff, mypy, import-linter y `scripts/arch/verify.py` en verde.
- El contrato técnico (API-001) ya describía ambos endpoints con estos mismos campos y ejemplos, así que no requirió cambios; el manual pasó los dos endpoints a «Disponible» y explica el ejecutor simulado.

**Decisiones adicionales:**
- Las respuestas reutilizan los dataclasses del dominio (`Progress`, `JobSummary`, `JobError`) como modelos de pydantic, en vez de duplicarlos; el chequeo de código duplicado de arquitectura (CR-003) lo exigía.
- `create_app` recibe `job_runner`, `job_scheduler` y `clock` opcionales (por defecto: ejecutor simulado, hilos y reloj del sistema); las pruebas inyectan un programador que no ejecuta para fijar el estado `QUEUED`.
- `NotDownloadedKey` ganó el campo `sri_message` (MD-005), que el manual ya documentaba.
- El mensaje del `409` repite el RUC parcialmente oculto y el porcentaje del trabajo activo, como en el ejemplo del contrato.
- El ejecutor simulado simula 20 claves con una pausa de 1 s por paso y respeta la señal de cancelación; no pide captcha.

### TK-006: Prueba de punta a punta del ciclo de vida del trabajo

<!-- unit:id=TK-006 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 19:10
**Implementador:** Patricio / Claude / claude-sonnet-5-5
**Finalizado:** 2026-11-16 19:10

**Archivos:**
```
+ tests/integration/api/test_ciclo_vida_trabajo.py
+ tests/integration/api/test_clave_no_se_filtra.py
```

**Notas:**
- 11 pruebas de integración en verde; no hizo falta cambiar código de producción. Ruff, mypy, import-linter y `scripts/arch/verify.py` en verde.
- El ciclo completo se prueba con el ejecutor simulado real y una espera que se detiene a mitad (8 de 20 claves) para observar `RUNNING`, el progreso, la estimación y el `409`.

