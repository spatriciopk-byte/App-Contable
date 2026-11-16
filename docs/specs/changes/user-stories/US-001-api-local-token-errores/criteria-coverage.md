# Reporte de cobertura — US-001-api-local-token-errores

**Veredicto:** ⚠️ APPROVED_WITH_NOTES (aprobado con observaciones)
**Fecha:** 2026-11-16 14:59
**Rama:** feature/US-001-api-local-token-errores
**Commit:** a2b7027
**Trabajo:** [US-001](./README.md)

## Resumen

Los 12 criterios de aceptación de la historia están cubiertos por los 24 casos de prueba: 23 con pruebas automatizadas que pasan y 1 manual por diseño (TC-002). Ningún criterio queda sin cubrir ni con prueba fallida. La única observación es que AC-001 se apoya en parte en un caso manual.

**Pruebas:** corrida `tests-only` de `quality-check` disparada ahora (commit a2b7027, 2026-11-16). Resultado por suite: unit `PASS` (87) · pruebas-integracion `PASS` (57) · architecture `PASS` (13 criterios, 0 violaciones).

**Cobertura de criterios de aceptación**

| Total | ✅ COVERED | ⚠️ PARTIAL | ❌ UNCOVERED |
| ----- | --------- | --------- | ------------ |
| 12 | 12 | 0 | 0 |

## Cobertura por criterio

Vista de veredicto: un criterio por fila. El detalle de qué lo prueba está en la matriz de abajo.

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | El servidor escucha solo en `127.0.0.1` | ✅ COVERED | Cobertura apoyada en TC-002 `Manual` (por diseño: requiere una IP distinta de la local); la parte automatizable la cubre TC-001. TC-001 en nivel E2E corre dentro de la suite `pruebas-integracion` |
| AC-002 | `GET /health` responde `200` con versión y estado, sin token | ✅ COVERED |  |
| AC-003 | Todo endpoint salvo `/health` exige Bearer; sin él `401 TOKEN_MISSING` | ✅ COVERED |  |
| AC-004 | Validación por `TokenValidator`; cualquier token no vacío es válido | ✅ COVERED |  |
| AC-005 | Resultados del validador traducidos a `401` o `403` con su código | ✅ COVERED |  |
| AC-006 | Toda respuesta de error usa el formato único con código del catálogo | ✅ COVERED |  |
| AC-007 | Error inesperado responde `500 INTERNAL_ERROR` sin trazas | ✅ COVERED | TC-015 declara `Unit, API Test`: ambos niveles los cubre la misma prueba, que usa `TestClient` |
| AC-008 | El token no se escribe en logs ni respuestas | ✅ COVERED |  |
| AC-009 | Sustituir el `TokenValidator` sin tocar endpoints ni casos de uso | ✅ COVERED |  |
| AC-010 | Puerto `8765` por defecto, configurable; puerto ocupado termina con mensaje | ✅ COVERED |  |
| AC-011 | Ruta inexistente `404` y método no permitido `405` con formato único | ✅ COVERED |  |
| AC-012 | Todo endpoint y código de error documentado en manual y OpenAPI | ✅ COVERED |  |

## Matriz de trazabilidad

Vista auditable: **una fila por cada combinación criterio × caso de prueba × tipo de prueba declarado**. Todas las pruebas automatizadas llevan el marcador `@pytest.mark.tc("TC-XXX")` que las vincula a su caso.

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | TC-001 | Integration | `tests/integration/api/test_arranque_servidor.py` | quality-check | ✅ PASS |
| AC-001 | TC-001 | E2E | `tests/integration/api/test_servidor_real_e2e.py` | quality-check | ✅ PASS |
| AC-001 | TC-002 | Manual | `test-cases/TC-002-servidor-conexion-externa-error.md` | Manual | — N/A |
| AC-002 | TC-003 | API Test | `tests/integration/api/test_health.py`, `tests/integration/api/test_servidor_real_e2e.py` | quality-check | ✅ PASS |
| AC-002 | TC-004 | API Test | `tests/integration/api/test_health.py` | quality-check | ✅ PASS |
| AC-003 | TC-005 | API Test | `tests/integration/api/test_autenticacion_bearer.py` | quality-check | ✅ PASS |
| AC-003 | TC-006 | API Test | `tests/integration/api/test_autenticacion_bearer.py`, `tests/integration/api/test_cr001_bearer_en_todas_las_rutas.py` | quality-check | ✅ PASS |
| AC-003 | TC-007 | API Test | `tests/integration/api/test_autenticacion_bearer.py` | quality-check | ✅ PASS |
| AC-004 | TC-008 | Unit | `tests/unit/test_any_token_validator.py`, `tests/unit/test_token_validator.py` | quality-check | ✅ PASS |
| AC-004 | TC-008 | API Test | `tests/integration/api/test_autenticacion_bearer.py` | quality-check | ✅ PASS |
| AC-004 | TC-009 | Unit | `tests/unit/test_any_token_validator.py` | quality-check | ✅ PASS |
| AC-005 | TC-010 | API Test | `tests/integration/api/test_autenticacion_bearer.py` | quality-check | ✅ PASS |
| AC-005 | TC-011 | API Test | `tests/integration/api/test_autenticacion_bearer.py` | quality-check | ✅ PASS |
| AC-005 | TC-012 | API Test | `tests/integration/api/test_autenticacion_bearer.py` | quality-check | ✅ PASS |
| AC-006 | TC-013 | Unit | `tests/unit/test_api_errors.py` | quality-check | ✅ PASS |
| AC-006 | TC-013 | API Test | `tests/integration/api/test_cr002_formato_error_unico.py` | quality-check | ✅ PASS |
| AC-006 | TC-014 | Unit | `tests/unit/test_api_errors.py` | quality-check | ✅ PASS |
| AC-007 | TC-015 | Unit | `tests/unit/test_api_errors.py` | quality-check | ✅ PASS |
| AC-007 | TC-015 | API Test | `tests/unit/test_api_errors.py` | quality-check | ✅ PASS |
| AC-008 | TC-016 | Integration | `tests/integration/api/test_autenticacion_bearer.py`, `tests/unit/test_any_token_validator.py` | quality-check | ✅ PASS |
| AC-009 | TC-017 | Integration | `tests/integration/api/test_autenticacion_bearer.py`, `tests/unit/test_token_validator.py` | quality-check | ✅ PASS |
| AC-010 | TC-018 | Unit | `tests/unit/test_server_settings.py`, `tests/unit/test_main.py` | quality-check | ✅ PASS |
| AC-010 | TC-018 | Integration | `tests/integration/api/test_arranque_servidor.py` | quality-check | ✅ PASS |
| AC-010 | TC-019 | Unit | `tests/unit/test_server_settings.py`, `tests/unit/test_main.py` | quality-check | ✅ PASS |
| AC-010 | TC-020 | Integration | `tests/integration/api/test_arranque_servidor.py`, `tests/unit/test_main.py` | quality-check | ✅ PASS |
| AC-011 | TC-021 | API Test | `tests/unit/test_api_errors.py`, `tests/integration/api/test_servidor_real_e2e.py` | quality-check | ✅ PASS |
| AC-011 | TC-022 | API Test | `tests/integration/api/test_health.py`, `tests/unit/test_api_errors.py` | quality-check | ✅ PASS |
| AC-012 | TC-023 | Integration | `tests/integration/api/test_cr004_endpoints_en_manual.py`, `tests/integration/api/test_cr006_openapi_completo.py` | quality-check | ✅ PASS |
| AC-012 | TC-024 | Integration | `tests/integration/api/test_cr005_errores_en_manual.py` | quality-check | ✅ PASS |

## Observaciones y pendientes

- El repositorio no tiene una suite `e2e` separada: la prueba E2E de TC-001 (servidor real como proceso hijo) corre dentro de `pruebas-integracion`, que pasó.
- Las advertencias de la corrida (`StarletteDeprecationWarning` por usar `httpx` con `TestClient`) no afectan a ningún resultado.

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=618f481bd635c07448b055875e6fa1e31bf12ee8 · spec=ae5d9d53e4071f8a5ac488fb57957b5779b5c1ef · generated=2026-11-16 -->
