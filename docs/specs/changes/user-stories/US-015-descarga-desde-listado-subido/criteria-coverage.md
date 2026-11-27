# Reporte de cobertura — US-015-descarga-desde-listado-subido

**Veredicto:** ⚠️ Aprobado con observaciones
**Fecha:** 2026-11-27 17:45
**Rama:** feature/US-015-descarga-desde-listado-subido
**Commit:** 48bc9d9
**Trabajo:** [US-015](./README.md)

## Resumen

Los nueve criterios de aceptación tienen pruebas automatizadas que pasan; ninguno queda sin cubrir. Dos criterios (`AC-005` y `AC-008`) tienen un límite de cobertura que conviene conocer antes de integrar, y la historia no tiene casos de prueba (`TC-XXX`) documentados: el mapeo se infirió de las pruebas del repositorio.

**Pruebas:** caché fresca de `quality-check` (commit 48bc9d9, 2026-11-27). unit `PASS` · pruebas-integracion `PASS`.

**Cobertura de criterios de aceptación**

| Total | ✅ Cubiertos | ⚠️ Parciales | ❌ No cubiertos |
| ----- | ------------ | ------------ | --------------- |
| 9     | 7            | 2            | 0               |

## Cobertura por criterio

Vista de veredicto: un criterio por fila. El detalle de qué lo prueba está en la matriz de abajo.

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | Endpoint `POST /v1/downloads/from-listing` por multipart con token Bearer | ✅ Cubierto | Mapeo inferido de las pruebas, sin `TC-XXX` |
| AC-002 | Lectura con `parse_listing`, varios meses y tipos, claves repetidas e inválidas | ✅ Cubierto | Mapeo inferido, sin `TC-XXX` |
| AC-003 | `422` con detalle ante un listado sin las 12 columnas, vacío o sin claves | ✅ Cubierto | Mapeo inferido, sin `TC-XXX` |
| AC-004 | Cliente desde `IDENTIFICACION_RECEPTOR`; `422` con varios receptores o `identification` distinta | ✅ Cubierto | Mapeo inferido, sin `TC-XXX` |
| AC-005 | `202` con `job_id`, sin portal ni clave del SRI; consultar y cancelar; `409` con otro trabajo activo | ⚠️ Parcial | `202`, `GET`, `409` y «sin portal» tienen prueba. Ninguna prueba cancela con `DELETE` un trabajo `LISTING`; la cancelación está probada solo para trabajos `DOWNLOAD` y el caso de uso es el mismo |
| AC-006 | Aplica `download_mode`, descarga, registra el estado y concilia; reanuda sin duplicar | ✅ Cubierto | Mapeo inferido, sin `TC-XXX` |
| AC-007 | El trabajo del portal usa el mismo caso de uso compartido | ✅ Cubierto | Las pruebas existentes de `RealJobRunner` pasan sin cambios y el servicio tiene sus propias pruebas |
| AC-008 | `413` sobre el límite, archivo no conservado, sin contenido ni RUC completo en la bitácora | ⚠️ Parcial | El `413` está probado por `Content-Length` y por tamaño real. «No se conserva» tiene una aserción débil, y no hay una prueba que compruebe la bitácora de un trabajo `LISTING`: el enmascarado de la identificación lo prueba la suite de `AuditEvent` |
| AC-009 | Manual, contrato `API-003` y OpenAPI actualizados | ✅ Cubierto | Lo verifican las guardianas de `api/CR-004`, `CR-005` y `CR-006`; el contrato `API-003` existe pero no tiene prueba automática |

## Matriz de trazabilidad

Vista auditable: una fila por cada combinación criterio × caso de prueba × tipo de prueba.

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | — | Integration | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-002 | — | Unit | `tests/unit/test_create_download_from_listing.py`, `tests/unit/test_listing_recipients.py` | quality-check | ✅ PASS |
| AC-002 | — | Integration | `tests/integration/api/test_descarga_desde_listado.py` | quality-check | ✅ PASS |
| AC-003 | — | Unit | `tests/unit/test_create_download_from_listing.py` | quality-check | ✅ PASS |
| AC-003 | — | Integration | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-004 | — | Unit | `tests/unit/test_create_download_from_listing.py` | quality-check | ✅ PASS |
| AC-004 | — | Integration | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-005 | — | Integration | `tests/integration/api/test_from_listing.py`, `tests/integration/api/test_descarga_desde_listado.py` | quality-check | ✅ PASS |
| AC-005 | — | Unit | `tests/unit/test_real_job_runner.py`, `tests/unit/test_download_job.py` | quality-check | ✅ PASS |
| AC-005 | — | Integration (cancelación de `LISTING`) | — | — | ❌ UNCOVERED |
| AC-006 | — | Unit | `tests/unit/test_download_from_listing.py`, `tests/unit/test_real_job_runner.py` | quality-check | ✅ PASS |
| AC-006 | — | Integration | `tests/integration/api/test_descarga_desde_listado.py` | quality-check | ✅ PASS |
| AC-007 | — | Unit | `tests/unit/test_download_from_listing.py`, `tests/unit/test_real_job_runner.py` | quality-check | ✅ PASS |
| AC-008 | — | Integration | `tests/integration/api/test_from_listing.py` | quality-check | ✅ PASS |
| AC-008 | — | Integration (bitácora de `LISTING`) | — | — | ❌ UNCOVERED |
| AC-009 | — | Integration | `tests/integration/api/test_cr004_endpoints_en_manual.py`, `test_cr005_errores_en_manual.py`, `test_cr006_openapi_completo.py` | quality-check | ✅ PASS |

## Observaciones y pendientes

- La historia no tiene carpeta `test-cases/`: ningún criterio tiene `TC-XXX`. Si se quiere trazabilidad declarada, `/test-define US-015` puede generarlos a partir de estos criterios.
- La suite `coverage` pasó (99,22 %), sin observaciones.

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=1eaf1e531c483f01cc7864748a01b13664d101ed · spec=b42468109d3eae3d00960eec030c25bff2f91799 · generated=2026-11-27 -->
