# Reporte de cobertura — US-015-descarga-desde-listado-subido

**Veredicto:** ✅ Aprobado
**Fecha:** 2026-11-27 20:00
**Rama:** main
**Commit:** 88dbf92
**Trabajo:** [US-015](./README.md)

## Resumen

Los 9 criterios de aceptación tienen casos de prueba en `Ready` ([20 TC](./test-cases/README.md)) y cada caso tiene su prueba automatizada vinculada con `@pytest.mark.tc`. Todas las pruebas pasan.

**Pruebas:** corrida de `quality-check` de esta sesión sobre el estado actual del código. unit `PASS` (936) · pruebas-integracion `PASS` (212) · cobertura de líneas y ramas 99,22 % (umbral 80 %).

**Cobertura de criterios de aceptación**

| Total | ✅ Cubiertos | ⚠️ Parciales | ❌ No cubiertos |
| ----- | ------------ | ------------ | --------------- |
| 9 | 9 | 0 | 0 |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | El sistema DEBE exponer `POST /v1/downloads/from-listing` que reciba el listado `.txt` del SRI por `multipart/… | ✅ Cubierto | TC-001, TC-002 |
| AC-002 | El sistema DEBE leer el listado con la misma lectura que el listado del portal (`parse_listing`), aceptar arch… | ✅ Cubierto | TC-003, TC-004 |
| AC-003 | El sistema DEBE responder `422` con el detalle del error de formato cuando el archivo no tenga las 12 columnas… | ✅ Cubierto | TC-005, TC-006 |
| AC-004 | El sistema DEBE tomar el cliente de la columna `IDENTIFICACION_RECEPTOR`, y DEBE responder `422` sin crear tra… | ✅ Cubierto | TC-007, TC-008, TC-009 |
| AC-005 | El sistema DEBE responder `202` con el `job_id` y la ubicación del trabajo, DEBE ejecutarlo en segundo plano s… | ✅ Cubierto | TC-010, TC-011, TC-012 |
| AC-006 | El sistema DEBE aplicar `download_mode`, descargar los XML por el web service, registrar el estado de cada cla… | ✅ Cubierto | TC-013, TC-014, TC-015 |
| AC-007 | El trabajo de descarga actual DEBE obtener sus XML llamando al mismo caso de uso compartido `DownloadFromListi… | ✅ Cubierto | TC-016 |
| AC-008 | El sistema DEBE rechazar con `413` un archivo mayor al límite configurable (por defecto 5 MB), NO DEBE conserv… | ✅ Cubierto | TC-017, TC-018, TC-019 |
| AC-009 | El sistema DEBE actualizar en el mismo cambio el manual de la API, el contrato técnico `docs/architecture/api-… | ✅ Cubierto | TC-020 |

## Matriz de trazabilidad

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | TC-001 | API Test | `tests/integration/api/test_descarga_desde_listado.py`<br>`tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-001 | TC-002 | API Test | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-002 | TC-003 | Unit | `tests/unit/test_create_download_from_listing.py` | quality-check | ✅ PASS |
| AC-002 | TC-003 | API Test | `tests/integration/api/test_descarga_desde_listado.py`<br>`tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-002 | TC-004 | Unit | `tests/unit/test_create_download_from_listing.py` | quality-check | ✅ PASS |
| AC-003 | TC-005 | Unit | `tests/unit/test_create_download_from_listing.py` | quality-check | ✅ PASS |
| AC-003 | TC-005 | API Test | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-003 | TC-006 | Unit | `tests/unit/test_create_download_from_listing.py` | quality-check | ✅ PASS |
| AC-003 | TC-006 | API Test | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-004 | TC-007 | API Test | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-004 | TC-008 | Unit | `tests/unit/test_create_download_from_listing.py` | quality-check | ✅ PASS |
| AC-004 | TC-008 | API Test | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-004 | TC-009 | API Test | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-005 | TC-010 | Integration | `tests/integration/api/test_descarga_desde_listado.py` | quality-check | ✅ PASS |
| AC-005 | TC-011 | API Test | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-005 | TC-012 | API Test | `tests/integration/api/test_descarga_desde_listado.py`<br>`tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-006 | TC-013 | Integration | `tests/integration/api/test_descarga_desde_listado.py` | quality-check | ✅ PASS |
| AC-006 | TC-014 | Unit | `tests/unit/test_download_from_listing.py` | quality-check | ✅ PASS |
| AC-006 | TC-014 | Integration | `tests/integration/api/test_descarga_desde_listado.py` | quality-check | ✅ PASS |
| AC-006 | TC-015 | Unit | `tests/unit/test_create_download_from_listing.py` | quality-check | ✅ PASS |
| AC-006 | TC-015 | API Test | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-007 | TC-016 | Unit | `tests/unit/test_real_job_runner.py` | quality-check | ✅ PASS |
| AC-008 | TC-017 | API Test | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-008 | TC-018 | API Test | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-008 | TC-019 | Integration | `tests/integration/api/test_descarga_desde_listado.py`<br>`tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-009 | TC-020 | Integration | `tests/integration/api/test_cr004_endpoints_en_manual.py`<br>`tests/integration/api/test_cr005_errores_en_manual.py`<br>`tests/integration/api/test_cr006_openapi_completo.py` | quality-check | ✅ PASS |

## Observaciones y pendientes

- Los resultados de las dos filas de `API Test` y `Integration` salen de la suite `pruebas-integracion` (`tests/integration`); los de `Unit`, de `tests/unit`. La suite `coverage` pasó sin observaciones.
- El contrato `API-003` no tiene prueba automática: lo cubren las guardianas `api/CR-004`, `CR-005` y `CR-006` solo en lo que verifican del manual y del OpenAPI.

<!-- coverage-verify:verdict=APPROVED · fingerprint=c3f755e98341d2e31cffe1b42287c7d0a50380a8 · spec=6da31432f1074e3ea5c951f91f096d7cde53001e · generated=2026-11-27 -->
