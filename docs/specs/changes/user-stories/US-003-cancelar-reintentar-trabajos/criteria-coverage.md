# Reporte de cobertura — US-003-cancelar-reintentar-trabajos

**Veredicto:** ⚠️ Aprobado con notas
**Fecha:** 2026-11-17 13:10
**Rama:** feature/US-003-cancelar-reintentar-trabajos
**Commit:** ab5889f
**Trabajo:** [US-003](./README.md)

## Resumen

Los 8 criterios de aceptación tienen pruebas automatizadas que pasan. La historia no tiene casos de prueba documentados (`test-cases/`), por lo que el mapeo criterio ↔ prueba se infirió de los tests del repo y no de TC-XXX declarados.

**Pruebas:** resultados tomados de la corrida de `quality-check` (commit ab5889f, 2026-11-17). unit `PASS` · coverage `PASS` · pruebas-integracion `PASS`.

**Cobertura de criterios de aceptación**

| Total | ✅ Cubierto | ⚠️ Parcial | ❌ No cubierto |
| ----- | ---------- | ---------- | ------------- |
| 8     | 8          | 0          | 0             |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | `DELETE` de un trabajo en curso lo deja `CANCELLED`, conserva lo procesado y libera recursos | ✅ Cubierto | Mapeo inferido, sin TC. La liberación del navegador no es verificable aún: el runner real no existe. |
| AC-002 | `DELETE` sobre trabajo terminado → `409 JOB_ALREADY_FINISHED`; inexistente → `404 JOB_NOT_FOUND` | ✅ Cubierto | Mapeo inferido, sin TC |
| AC-003 | Al detener el servidor el trabajo en curso termina interrumpido conservando lo procesado | ✅ Cubierto | Mapeo inferido, sin TC |
| AC-004 | `POST .../retry` sobre trabajo con claves `FALTANTE` → `202` con `job_id` nuevo | ✅ Cubierto | Mapeo inferido, sin TC |
| AC-005 | El reintento consulta solo claves `FALTANTE` | ✅ Cubierto | Mapeo inferido, sin TC; verificado sobre el caso de uso, no contra el web service (aún inexistente) |
| AC-006 | El reintento no inicia sesión ni requiere/almacena la clave del SRI | ✅ Cubierto | Mapeo inferido, sin TC |
| AC-007 | `409 JOB_NOT_RETRYABLE`, `404 JOB_NOT_FOUND` y `409 JOB_IN_PROGRESS` en el reintento | ✅ Cubierto | Mapeo inferido, sin TC |
| AC-008 | La cancelación se solicita por el puerto de ejecución | ✅ Cubierto | Mapeo inferido, sin TC |

## Matriz de trazabilidad

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | — | Unit | `tests/unit/test_cancel_download_job.py` | quality-check | ✅ Aprobó |
| AC-001 | — | Integration | `tests/integration/api/test_cancelar_trabajo.py` | quality-check | ✅ Aprobó |
| AC-002 | — | Unit | `tests/unit/test_cancel_download_job.py` | quality-check | ✅ Aprobó |
| AC-002 | — | Integration | `tests/integration/api/test_cancelar_trabajo.py` | quality-check | ✅ Aprobó |
| AC-003 | — | Unit | `tests/unit/test_parada_servidor.py` | quality-check | ✅ Aprobó |
| AC-004 | — | Unit | `tests/unit/test_retry_missing_keys.py` | quality-check | ✅ Aprobó |
| AC-004 | — | Integration | `tests/integration/api/test_reintentar_trabajo.py` | quality-check | ✅ Aprobó |
| AC-005 | — | Unit | `tests/unit/test_retry_missing_keys.py` | quality-check | ✅ Aprobó |
| AC-006 | — | Unit | `tests/unit/test_retry_missing_keys.py` | quality-check | ✅ Aprobó |
| AC-006 | — | Integration | `tests/integration/api/test_reintentar_trabajo.py` | quality-check | ✅ Aprobó |
| AC-007 | — | Unit | `tests/unit/test_retry_missing_keys.py` | quality-check | ✅ Aprobó |
| AC-007 | — | Integration | `tests/integration/api/test_reintentar_trabajo.py` | quality-check | ✅ Aprobó |
| AC-008 | — | Unit | `tests/unit/test_cancel_download_job.py`, `tests/unit/test_arquitectura_ejecutor.py` | quality-check | ✅ Aprobó |

## Observaciones y pendientes

- La historia no tiene casos de prueba (`TC-XXX`); conviene definirlos con `test-define` si se quiere trazabilidad declarada.

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=75289f7e2792f4c9919b856d622da6cd568a3bb1 · spec=45d6a0fd5fa15e9e267cd6c91bb599d0ca24a5d5 · generated=2026-11-17 -->
