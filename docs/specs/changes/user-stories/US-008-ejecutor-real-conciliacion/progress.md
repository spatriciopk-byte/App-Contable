---
type: progress
work: US-008
status: Done
kind: user-story
created: "2026-11-18 14:00"
updated: "2026-11-18 19:30"
---
# Progreso

## US-008-ejecutor-real-conciliacion: Ejecutor real de descargas: conciliación, reanudación y modos

## Unidades

### TK-001: Estado de claves por cliente

<!-- unit:id=TK-001 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 14:00
**Finalizado:** 2026-11-18 14:20
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
~ src/sri_descargas/domain/enums/key_final_status_enum.py
~ src/sri_descargas/application/ports/key_state_repository.py
~ src/sri_descargas/infrastructure/memory/in_memory_key_state_repository.py
+ tests/unit/test_in_memory_key_state_repository.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.
- El plan citaba `test_in_memory_key_state_repository.py` como archivo a modificar, pero no existía: se creó. La compatibilidad con el reintento de US-003 se comprueba aquí y con `test_retry_missing_keys.py` y la integración del reintento, que siguen en verde sin cambios.

**Decisiones adicionales:**
- `KeyFinalStatus.DOWNLOADED` se añade al enum que describe el estado de `NotDownloadedKey`; **nunca** debe aparecer en `summary.not_downloaded` (queda dicho en su docstring) y la API no lo expone.
- El puerto gana `record_state`, `state_of` y `states_for` (por identificación del cliente; `states_for` devuelve una copia) y conserva `record`/`missing_keys` por trabajo, que usa el reintento de US-003. Una clave se guarda una sola vez por cliente: registrar otra vez reemplaza su estado (BR-02).

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.

### TK-002: Selección de claves por modo de descarga y reanudación

<!-- unit:id=TK-002 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 14:30
**Finalizado:** 2026-11-18 14:45
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/key_selection.py
+ tests/unit/test_key_selection.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.

**Decisiones adicionales:**
- `SELECTION_RULES` es una tabla modo → estados que se consultan (`None` = clave nueva): `PENDING` {nueva, `MISSING`}, `FAILED_ONLY` {`MISSING`, `NOT_AUTHORIZED`}, `ALL` {nueva, `DOWNLOADED`, `MISSING`, `NOT_AUTHORIZED`}. `INVALID` no está en ninguna regla y nunca se consulta.
- `select_keys` conserva el orden, descarta repetidas y no necesita el modo `RETRY`: el reintento de US-003 ya trae sus claves explícitas (`keys_to_query`).
- `ALL` selecciona también las ya `DOWNLOADED`, pero `DownloadVoucherXml` reutiliza el XML guardado si es válido sin consultar; el SRS-001 no dice si `ALL` debe forzar una nueva consulta, así que no se fuerza.

### TK-003: RealJobRunner: orquestación de sesión, listado y descarga

<!-- unit:id=TK-003 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 15:45
**Finalizado:** 2026-11-18 17:10
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/infrastructure/real_job_runner.py
~ src/sri_descargas/application/ports/job_runner.py
~ src/sri_descargas/application/ports/key_state_repository.py
~ src/sri_descargas/application/use_cases/download_voucher_xml.py
~ src/sri_descargas/application/use_cases/run_download_job.py
~ src/sri_descargas/infrastructure/memory/in_memory_key_state_repository.py
+ tests/unit/real_runner_support.py
+ tests/unit/test_real_job_runner.py
~ tests/unit/job_fakes.py
~ tests/unit/test_download_voucher_xml.py
~ tests/unit/test_in_memory_key_state_repository.py
~ tests/unit/test_run_download_job_audit.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.
- **Nada se probó contra el portal ni el SRI reales**: el ejecutor solo se ejercitó con dobles de sesión, listado, consulta y almacén. El adaptador real (`PlaywrightPortalSession` + `PlaywrightListingFetcher` + `DownloadVoucherXml`) se compone en TK-006.

**Decisiones adicionales:**
- Para registrar los pasos en la bitácora (AC-009) sin cambiar la firma de `JobRunner.run`, se añadió el protocolo `StepRecordingReporter` (con `record_step`) y `JobProgressReporter` lo implementa reenviando a `AuditLog.record` con el `run_id` de la ejecución; el ejecutor lo usa solo si el reportero lo soporta. Pasos propios: `p05 descarga-xml` y `p06 conciliacion`.
- `DownloadVoucherXml.execute_all` gana `on_result`: el ejecutor guarda el estado de cada clave y el avance en cuanto termina, así que una cancelación o un error de escritura dejan lo ya bajado en `DESCARGADO` (AC-007).
- El puerto de estado gana `record_detail` y `details_for` (el detalle de las no descargadas por cliente, que el resumen necesita al reanudar y que `record_state` borra al pasar a `DOWNLOADED`).
- El navegador se abre solo para los listados y se cierra **antes** de descargar los XML, que usan el web service público.
- Una clave nueva que el modo `FAILED_ONLY` no consulta queda sin estado y **no se cuenta** en el resumen (ni en `listed` ni en `valid`), para que el cuadre de totales se cumpla; el SRS-001 no dice cómo contarla.
- Un reintento (`RETRY`) no abre el portal ni usa la clave del SRI: consulta las `keys_to_query` y su resumen es sobre esas claves (MD-004).
- Los progresos informan mes y día de la última clave procesada, `downloaded` con las descargadas, `total` con las seleccionadas y `remaining` con las pendientes.
- La clave del SRI solo se usa en variables locales (`PortalCredentials`) y se descarta con `del` al terminar el listado.

### TK-004: Conciliación y resumen final del trabajo

<!-- unit:id=TK-004 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 15:00
**Finalizado:** 2026-11-18 15:30
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/reconciliation.py
+ tests/unit/test_reconciliation.py
~ src/sri_descargas/domain/enums/missing_reason_enum.py
~ src/sri_descargas/domain/authorization_errors.py
~ tests/unit/test_voucher_classification.py
~ tests/unit/test_download_voucher_xml.py
~ tests/integration/test_descarga_xml_sri.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.
- Se implementa antes que TK-003 porque el ejecutor real necesita la conciliación para construir su resumen; TK-003 no depende de ella en el plan, pero sí la usa.

**Decisiones adicionales:**
- **Corrección de US-007 (commit aparte):** MD-005 define los motivos de `MISSING` en inglés (`NOT_FOUND`, `RETRIES_EXHAUSTED`, `DATE_OUT_OF_RANGE`, `INVALID_XML`) y US-007 los había dejado en español (`NO_ENCONTRADO`, `RED_AGOTADA`, `FUERA_DE_RANGO`, `XML_INVALIDO`, los nombres del SRS-001). `MissingReason` ahora usa los valores del contrato; el Excel y la bitácora (US-009 y siguientes) deberán traducirlos a los nombres del SRS.
- `reconcile(valid_keys, invalid_keys, downloaded, not_downloaded, date_from, date_to, outputs, complete)` es una función pura del dominio. Con `complete=True` exige el cuadre `descargadas + no autorizadas + faltantes = válidas` (`ReconciliationError`); con `complete=False` (trabajo cancelado o fallido) las claves no alcanzadas no se cuentan, como indica MD-004.
- Una clave descargada y a la vez no descargada es una contradicción (`ReconciliationError`); las entradas de `not_downloaded` ajenas al listado se ignoran y las repetidas cuentan una vez. Las claves fuera del rango (`outside_requested_period`) siguen contadas también en su estado.
- La lista `not_downloaded` del resumen une las `NOT_AUTHORIZED` y `MISSING` válidas con las `INVALID`, como pide MD-004.

### TK-005: Cancelación y errores de ejecución con cierre de recursos

<!-- unit:id=TK-005 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 17:20
**Finalizado:** 2026-11-18 17:50
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ tests/unit/test_real_job_runner_shutdown.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.
- No hizo falta código nuevo de `src/`: el cierre del navegador (`with self._session.open(...)`), el guardado de cada clave en cuanto termina y el `STORAGE_ERROR` ya salían del diseño de TK-003 y de `XmlVoucherStore`/`RunDownloadJob`; esta tarea los fija con pruebas de cancelación, parada del servidor y errores.

**Decisiones adicionales:**
- Un login rechazado, un fallo del listado o un error de escritura terminan el trabajo en `FAILED` con su código y descartan la clave del SRI; un error durante la descarga adjunta el resumen parcial al trabajo `FAILED` (`JobFailedError.summary`, que `RunDownloadJob` conserva y registra para el reintento), como pide AC-006 y MD-004; un fallo anterior a la descarga (login rechazado, listado) no tiene qué resumir.
- Un error inesperado al descargar termina en `INTERNAL_ERROR` con un mensaje fijo que no contiene el detalle (ni la clave del SRI).
- La prueba de la parada del servidor usa un doble de consulta que bloquea la primera clave hasta que llega la parada; accede al descargador del ejecutor por un atributo privado, solo en la prueba.


### TK-006: Composición en create_app, reintento con estado real y prueba de integración

<!-- unit:id=TK-006 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-18 18:00
**Finalizado:** 2026-11-18 19:30
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/enums/runner_kind_enum.py
+ src/sri_descargas/infrastructure/real_runner_factory.py
~ src/sri_descargas/infrastructure/config/app_settings.py
~ src/sri_descargas/infrastructure/sri_portal/playwright_portal_session.py
~ src/sri_descargas/interfaces/api/app.py
~ src/sri_descargas/domain/job_errors.py
~ src/sri_descargas/application/use_cases/run_download_job.py
~ src/sri_descargas/infrastructure/real_job_runner.py
~ tests/unit/test_real_job_runner_shutdown.py
~ src/sri_descargas/__main__.py
~ .env.dev
~ .env.qa
~ .env.prod
~ docs/manual-api/README.md
~ docs/architecture/api-descargas/apis/API-001-trabajos-descarga.md
~ docs/architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md
+ tests/unit/test_job_runner_selection.py
+ tests/integration/api/test_descarga_real_con_dobles.py
~ tests/unit/real_runner_support.py
~ tests/unit/test_app_settings.py
~ tests/unit/test_config_repository_rules.py
~ tests/unit/test_main.py
~ tests/unit/test_parada_servidor.py
~ tests/integration/test_arranque_carpetas.py
~ tests/integration/api/test_arranque_servidor.py
~ tests/integration/api/test_configuracion_documentada.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.
- **Nunca se ejecutó con el portal ni el web service reales.** La prueba de integración de la API usa dobles de sesión, listado y consulta; la verificación de punta a punta (Edge, login, captcha, listado, descarga) es manual, con las credenciales de desarrollo.
- Los `.env.dev`, `.env.qa` y `.env.prod` quedan con `SRI_DESCARGAS_RUNNER=real`: **al arrancar el servidor y crear un trabajo se abre Edge en ese equipo**. Para probar la API sin el SRI, poner `simulado` en un `.env` local (ignorado por git) o en la variable de entorno.
- Quien ya tenga un `.env` local o variables de entorno propias debe añadir `SRI_DESCARGAS_PROFILES_DIR` y `SRI_DESCARGAS_RUNNER`: son obligatorias y sin valor por defecto.

**Decisiones adicionales:**
- Variables nuevas **obligatorias** en cada `.env.<ambiente>` (decisión del usuario): `SRI_DESCARGAS_RUNNER` (`real` o `simulado`) y `SRI_DESCARGAS_PROFILES_DIR` (con el argumento `--profiles-dir`). `RunnerKind` es un enum nuevo de dominio con esos valores.
- `create_app` elige el ejecutor con `choose_job_runner` (público para poder probarlo): un `job_runner` inyectado gana; sin `settings` se usa el simulado; el real exige la lista blanca (`ValueError` si falta). La composición concreta vive en `infrastructure/real_runner_factory.py`.
- `create_app` acepta `key_states` para que el ejecutor y el reintento compartan el estado de las claves; la bitácora mensual recibe el capturador de pantalla de Playwright solo con el ejecutor real.
- `PlaywrightPortalSession` toma el registro de pasos del reportero del trabajo (`StepRecordingReporter`) cuando no se le inyecta uno, y crea la espera del captcha por apertura con ese registro; así los pasos de login y captcha llegan a la bitácora del trabajo.
- Manual de la API (ADR-009) y contrato (`API-001`, `FL-001`) actualizados con el ejecutor real y simulado, las variables nuevas y el reparto de los motivos de `MISSING`.

