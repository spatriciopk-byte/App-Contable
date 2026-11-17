# Reporte de cobertura — US-008-ejecutor-real-conciliacion

**Veredicto:** ⚠️ Aprobado con observaciones
**Fecha:** 2026-11-18 20:25
**Rama:** feature/US-008-ejecutor-real-conciliacion
**Commit:** 79fa0c9
**Trabajo:** [US-008](./README.md)

## Resumen

Los nueve criterios están cubiertos por pruebas automatizadas que pasan, incluida una prueba de integración de la API con el ejecutor real y dobles. Ninguna prueba ejercitó el portal ni el web service del SRI reales, así que el flujo de punta a punta sigue pendiente de verificación manual.

**Pruebas:** caché fresca de `quality-check` (commit 79fa0c9, 2026-11-18). unit `PASS` · pruebas-integracion `PASS`.

**Cobertura de criterios de aceptación**

| Total | ✅ Cubierto | ⚠️ Parcial | ❌ Sin cubrir |
| ----- | --------- | --------- | ------------ |
| 9     | 9         | 0         | 0            |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | Ejecutor real tras el puerto `JobRunner`, sin tocar los endpoints, y simulado conservado | ✅ Cubierto | Mapeo inferido (la US no tiene test cases). Con dobles; sin portal ni SRI reales. |
| AC-002 | Estado final por clave y totales que cuadran con las válidas | ✅ Cubierto | Mapeo inferido. |
| AC-003 | Reanudar por clave sin duplicar | ✅ Cubierto | Mapeo inferido. |
| AC-004 | Modos `PENDING`, `FAILED_ONLY` y `ALL`; las inválidas nunca se consultan | ✅ Cubierto | Mapeo inferido. `ALL` no fuerza una nueva consulta de un XML válido guardado. |
| AC-005 | Claves fuera del rango pedido: descargadas, contadas y guardadas en su mes | ✅ Cubierto | Mapeo inferido. |
| AC-006 | Estado final (`COMPLETED`, `COMPLETED_WITH_MISSING`, `FAILED`, `CANCELLED`) con resumen y no descargados | ✅ Cubierto | Mapeo inferido. |
| AC-007 | Ante cancelación o error de escritura: descargadas en `DESCARGADO`, navegador cerrado, `CANCELLED` o `FAILED`/`STORAGE_ERROR` | ✅ Cubierto | Mapeo inferido. Navegador simulado. |
| AC-008 | El estado real alimenta el reintento sin portal ni clave del SRI | ✅ Cubierto | Mapeo inferido. |
| AC-009 | Sin guardar la clave del SRI y con cada paso en la bitácora | ✅ Cubierto | Mapeo inferido. |

## Matriz de trazabilidad

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | — | Unit | `tests/unit/test_job_runner_selection.py` | quality-check | ✅ Pasó |
| AC-001 | — | Integration | `tests/integration/api/test_descarga_real_con_dobles.py` | quality-check | ✅ Pasó |
| AC-002 | — | Unit | `tests/unit/test_reconciliation.py` | quality-check | ✅ Pasó |
| AC-002 | — | Unit | `tests/unit/test_real_job_runner.py` | quality-check | ✅ Pasó |
| AC-003 | — | Unit | `tests/unit/test_real_job_runner.py` | quality-check | ✅ Pasó |
| AC-003 | — | Unit | `tests/unit/test_in_memory_key_state_repository.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_key_selection.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_real_job_runner.py` | quality-check | ✅ Pasó |
| AC-005 | — | Unit | `tests/unit/test_reconciliation.py` | quality-check | ✅ Pasó |
| AC-005 | — | Unit | `tests/unit/test_real_job_runner.py` | quality-check | ✅ Pasó |
| AC-006 | — | Integration | `tests/integration/api/test_descarga_real_con_dobles.py` | quality-check | ✅ Pasó |
| AC-006 | — | Unit | `tests/unit/test_real_job_runner_shutdown.py` | quality-check | ✅ Pasó |
| AC-007 | — | Unit | `tests/unit/test_real_job_runner_shutdown.py` | quality-check | ✅ Pasó |
| AC-008 | — | Integration | `tests/integration/api/test_descarga_real_con_dobles.py` | quality-check | ✅ Pasó |
| AC-008 | — | Unit | `tests/unit/test_real_job_runner.py` | quality-check | ✅ Pasó |
| AC-009 | — | Unit | `tests/unit/test_real_job_runner.py` | quality-check | ✅ Pasó |
| AC-009 | — | Unit | `tests/unit/test_run_download_job_audit.py` | quality-check | ✅ Pasó |

## Observaciones y pendientes

- Verificación manual de punta a punta contra el portal y el web service reales, no ejecutada: abrir Edge, iniciar sesión, resolver un captcha, listar, descargar y reanudar. El adaptador de `sri_portal/` queda fuera de la cobertura por configuración.
- Los `.env.dev`, `.env.qa` y `.env.prod` quedan con `SRI_DESCARGAS_RUNNER=real`: al crear un trabajo se abre Edge en el equipo del servidor.
- BR-01, BR-02 y BR-04 también están cubiertas: BR-01 por el descarte de la clave y los reintentos sin portal, BR-02 por el estado único por clave y cliente, BR-04 por el conteo fuera de rango.

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=7067a70288d061a4d6bff0614b4a9e34293e781b · spec=d97709236887968e2ae6512d6aeb880f4d9c790c · generated=2026-11-18 -->
