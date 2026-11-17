---
type: progress
work: US-008
status: In Progress
kind: user-story
created: "2026-11-18 14:00"
updated: "2026-11-18 14:00"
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

<!-- unit:id=TK-003 · status=Pending -->
**Estado:** Pending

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

<!-- unit:id=TK-005 · status=Pending -->
**Estado:** Pending

### TK-006: Composición en create_app, reintento con estado real y prueba de integración

<!-- unit:id=TK-006 · status=Pending -->
**Estado:** Pending
