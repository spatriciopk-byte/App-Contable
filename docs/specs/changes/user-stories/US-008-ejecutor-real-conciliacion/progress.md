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

<!-- unit:id=TK-004 · status=Pending -->
**Estado:** Pending

### TK-005: Cancelación y errores de ejecución con cierre de recursos

<!-- unit:id=TK-005 · status=Pending -->
**Estado:** Pending

### TK-006: Composición en create_app, reintento con estado real y prueba de integración

<!-- unit:id=TK-006 · status=Pending -->
**Estado:** Pending
