# Reporte de cobertura — WI-002-configuracion-por-environment

**Veredicto:** ⚠️ Aprobado con observaciones
**Fecha:** 2026-11-16 15:00
**Rama:** feature/WI-002-configuracion-por-environment
**Commit:** 6f2830d
**Trabajo:** [WI-002](./README.md)

## Resumen

Los nueve criterios de aceptación tienen caso de prueba y artefacto que los valida, y todas las pruebas automatizadas pasaron. El veredicto lleva observaciones porque AC-007 y AC-008 se apoyan en parte en casos `Manual` por diseño (TC-014 y TC-015).

**Pruebas:** caché fresca de `quality-check` (commit 6f2830d, 2026-11-16). unit `PASS` · coverage `PASS` · pruebas-integracion `PASS`.

**Cobertura de criterios de aceptación**

| Total | ✅ Cubierto | ⚠️ Parcial | ❌ No cubierto |
| ----- | ----------- | ---------- | -------------- |
| 9     | 9           | 0          | 0              |

## Cobertura por criterio

Vista de veredicto: un criterio por fila. El detalle de qué lo prueba está en la matriz de abajo.

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | Host y puerto se leen de `SRI_DESCARGAS_HOST` y `SRI_DESCARGAS_PORT` (entorno o `.env`) | ✅ Cubierto | La fila Integration de TC-001 se ejecuta en la suite `unit`, con un archivo `.env` real en una carpeta temporal. |
| AC-002 | Precedencia `--port` > entorno > `.env` > defecto | ✅ Cubierto | — |
| AC-003 | Puerto fuera de rango, no numérico o host vacío terminan el arranque con código 1 | ✅ Cubierto | La fila Integration de TC-008 se cubre con `main()` simulando `run_server` (suite `unit`), sin arrancar un proceso real. |
| AC-004 | Sin literales de host ni puerto por defecto fuera de la clase de configuración | ✅ Cubierto | — |
| AC-005 | `.env.ejemplo` versionado y documentado; `.env` ignorado por git | ✅ Cubierto | — |
| AC-006 | `pydantic-settings` declarado en los tres archivos de dependencias | ✅ Cubierto | — |
| AC-007 | Manual, contrato y OpenAPI describen las variables; SRS-001, US-001 y TC reflejan la regla | ✅ Cubierto | Cobertura apoyada en TC-014 `Manual` (por diseño, revisión de documentos). |
| AC-008 | Pruebas, Ruff, mypy, import-linter y `verify.py` pasan con cobertura ≥ 80 % | ✅ Cubierto | Cobertura apoyada en TC-015 `Manual` (por diseño); el resultado lo respalda la corrida de `quality-check` de esta rama. |
| AC-009 | Host local (`127.0.0.1`, `localhost`, `::1`) o código 1 | ✅ Cubierto | La fila Integration de TC-017 se cubre con `main()` (suite `unit`). |

## Matriz de trazabilidad

Vista auditable: una fila por cada combinación criterio × caso de prueba × tipo de prueba declarado.

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | TC-001 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-001 | TC-001 | Integration | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-001 | TC-002 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-002 | TC-003 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-002 | TC-004 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-002 | TC-005 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-003 | TC-006 | Unit | `tests/unit/test_app_settings.py`, `tests/unit/test_main.py` | quality-check | ✅ PASS |
| AC-003 | TC-007 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-003 | TC-008 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-003 | TC-008 | Integration | `tests/unit/test_main.py` | quality-check | ✅ PASS |
| AC-004 | TC-009 | Unit | `tests/unit/test_config_repository_rules.py` | quality-check | ✅ PASS |
| AC-005 | TC-010 | Unit | `tests/unit/test_config_repository_rules.py` | quality-check | ✅ PASS |
| AC-005 | TC-011 | Unit | `tests/unit/test_config_repository_rules.py` | quality-check | ✅ PASS |
| AC-006 | TC-012 | Unit | `tests/unit/test_config_repository_rules.py` | quality-check | ✅ PASS |
| AC-007 | TC-013 | Integration | `tests/integration/api/test_configuracion_documentada.py` | quality-check | ✅ PASS |
| AC-007 | TC-014 | Manual | `test-cases/TC-014-ac007-especificaciones-reflejan-regla-host-happy.md` | Manual | — N/A |
| AC-008 | TC-015 | Manual | `test-cases/TC-015-ac008-bateria-de-calidad-completa-happy.md` | Manual | — N/A |
| AC-009 | TC-016 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-009 | TC-017 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-009 | TC-017 | Integration | `tests/unit/test_main.py` | quality-check | ✅ PASS |

## Observaciones y pendientes

- Las pruebas de este WI llevan el marcador `WI-002/TC-0XX` para distinguirlas de los TC de US-001, que usan numeración propia.
- Los casos TC-025 a TC-031 de US-001 (Host no permitido, CORS, lista blanca) no pertenecen a este WI: los cubrirá WI-003.

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=7fa1ef43e0eb8ce79f17aa2103c45054627a35b2 · spec=f0c4a9c00adb4f1183398f62bb577404e751dcb3 · generated=2026-11-16 -->
