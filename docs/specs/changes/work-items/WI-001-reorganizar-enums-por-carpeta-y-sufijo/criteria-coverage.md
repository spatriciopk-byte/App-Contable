# Reporte de cobertura — WI-001-reorganizar-enums-por-carpeta-y-sufijo

**Veredicto:** ⚠️ APPROVED_WITH_NOTES (aprobado con observaciones)
**Fecha:** 2026-11-16 15:31
**Rama:** feature/WI-001-reorganizar-enums-por-carpeta-y-sufijo
**Commit:** cd391b8
**Trabajo:** [WI-001](./README.md)

## Resumen

Los 6 criterios de aceptación tienen evidencia: 4 cubiertos por completo y 2 parcialmente. Ninguno queda sin cubrir ni con una prueba fallida. El WI no tiene casos de prueba (`TC-XXX`), por decisión del usuario al implementarlo; la trazabilidad sale de las pruebas del repositorio.

**Pruebas:** resultados de `quality-check` del commit cd391b8 (corrida del 2026-11-16): unit `PASS` (98) · cobertura `PASS` (155 pruebas, 100 %) · integración `PASS` (57) · arquitectura `PASS` (14 criterios).

**Cobertura de criterios de aceptación**

| Total | ✅ COVERED | ⚠️ PARTIAL | ❌ UNCOVERED |
| ----- | --------- | --------- | ------------ |
| 6 | 4 | 2 | 0 |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | Todo enum de producción en una carpeta `enums/` y en un archivo `<contenido>_enum.py` | ✅ COVERED | La suite `architecture` de `verify.py` (CR-007) lo comprueba sobre `src/` real y pasa |
| AC-002 | `ErrorCode` y `TokenValidationResult` en sus rutas nuevas; el puerto conserva solo el protocolo | ⚠️ PARTIAL | Las rutas nuevas las prueban los imports de las pruebas existentes; que el puerto no contenga más que el protocolo no tiene prueba propia (lo revisó `code-review`) |
| AC-003 | Clases con mismo nombre y valores; API, manual y OpenAPI idénticos | ✅ COVERED | Las pruebas de contrato (OpenAPI, manual, formato de error) siguen pasando; además el OpenAPI se comparó con el de `main` y es idéntico |
| AC-004 | Validación de arquitectura que falla con un enum mal ubicado o sin sufijo | ✅ COVERED |  |
| AC-005 | Sin reexportaciones: todos los imports apuntan a la ubicación nueva | ⚠️ PARTIAL | La ausencia del módulo antiguo no tiene una prueba propia; se cumple porque el código y las pruebas importan solo las rutas nuevas y la suite pasa |
| AC-006 | Pruebas, Ruff, mypy, import-linter y `verify.py` pasan con cobertura mínima del 80 % | ✅ COVERED | 155 pruebas, 100 % de cobertura; el resto de herramientas sin errores |

## Matriz de trazabilidad

Una fila por criterio y tipo de prueba. Sin casos de prueba documentados, la columna TC no aplica.

| Criterio | Tipo | Evidencia | Ejecución | Resultado |
| -------- | ---- | --------- | --------- | --------- |
| AC-001 | Integration (arquitectura) | `scripts/arch/checks/architecture.py` (architecture/CR-007) | quality-check | ✅ PASS |
| AC-001 | Unit | `tests/unit/test_enum_rules.py` | quality-check | ✅ PASS |
| AC-002 | Unit | `tests/unit/test_api_errors.py`, `tests/unit/test_token_validator.py`, `tests/unit/test_any_token_validator.py` | quality-check | ✅ PASS |
| AC-003 | Integration | `tests/integration/api/test_cr006_openapi_completo.py`, `tests/integration/api/test_cr004_endpoints_en_manual.py`, `tests/integration/api/test_cr005_errores_en_manual.py`, `tests/integration/api/test_cr002_formato_error_unico.py` | quality-check | ✅ PASS |
| AC-004 | Unit | `tests/unit/test_enum_rules.py` | quality-check | ✅ PASS |
| AC-005 | Unit | `tests/unit/test_api_errors.py`, `tests/unit/test_token_validator.py` | quality-check | ✅ PASS |
| AC-006 | Suite completa | `pytest` con cobertura, Ruff, mypy, `lint-imports`, `verify.py` | quality-check | ✅ PASS |

## Observaciones y pendientes

- AC-002 y AC-005 son parciales porque son propiedades estructurales sin una prueba que las afirme. Se podrían cubrir con una prueba que compruebe que `sri_descargas.domain.error_codes` ya no se puede importar y que `token_validator.py` no define enum; no bloquea.
- El WI no define test cases; si se quiere trazabilidad por `TC-XXX`, se pueden crear con `/test-define`.

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=69517d5a564a913c92dc7bd012553a485e1ab64a · spec=3e0ea8c740c081f80ab4004fd0d5795325330f5e · generated=2026-11-16 -->
