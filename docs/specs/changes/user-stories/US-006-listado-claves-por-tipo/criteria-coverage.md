# Reporte de cobertura — US-006-listado-claves-por-tipo

**Veredicto:** ⚠️ Aprobado con observaciones
**Fecha:** 2026-11-17 20:25
**Rama:** feature/US-006-listado-claves-por-tipo
**Commit:** 8e5c6d4
**Trabajo:** [US-006](./README.md)

## Resumen

Seis de los siete criterios están cubiertos por pruebas automatizadas que pasan; AC-001 queda parcial porque el recorrido pide el mes completo en lugar de día a día. Nada está sin cubrir y las pruebas con el portal real siguen siendo manuales.

**Pruebas:** caché fresca de `quality-check` (commit 8e5c6d4, 2026-11-17). unit `PASS` · pruebas-integracion `PASS`.

**Cobertura de criterios de aceptación**

| Total | ✅ Cubierto | ⚠️ Parcial | ❌ Sin cubrir |
| ----- | --------- | --------- | ------------ |
| 7     | 6         | 1         | 0            |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | Obtener el listado `.txt` de cada mes y tipo con la sesión, recorriendo el período mes a mes y día a día sin pasar de hoy | ⚠️ Parcial | Mapeo inferido (la US no tiene test cases). Se recorre mes a mes pidiendo el mes completo; el «día a día» no se implementa literalmente (decisión anotada en `progress.md`). Con página simulada. |
| AC-002 | Conservar cada listado tal como llegó y registrar 0 para los vacíos sin error | ✅ Cubierto | Mapeo inferido. |
| AC-003 | Extraer claves, marcar `INVÁLIDA`, registrar cada válida una vez | ✅ Cubierto | Mapeo inferido. |
| AC-004 | Mes de emisión por los dígitos 1–8, sin importar el listado en que apareció | ✅ Cubierto | Mapeo inferido. |
| AC-005 | Listado con `VoucherType` como parámetro y registro de tipos | ✅ Cubierto | Mapeo inferido. |
| AC-006 | Tipo no habilitado rechazado con error en español, sin abrir el portal | ✅ Cubierto | Mapeo inferido. |
| AC-007 | Registro que mapea el código del portal al `VoucherType` del SRI | ✅ Cubierto | Mapeo inferido. |

## Matriz de trazabilidad

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | — | Unit | `tests/unit/test_fetch_voucher_listings.py` | quality-check | ✅ Pasó |
| AC-001 | — | Unit | `tests/unit/test_listing_fetcher_logic.py` | quality-check | ✅ Pasó |
| AC-002 | — | Unit | `tests/unit/test_fetch_voucher_listings.py` | quality-check | ✅ Pasó |
| AC-002 | — | Unit | `tests/unit/test_listing_file_store.py` | quality-check | ✅ Pasó |
| AC-003 | — | Unit | `tests/unit/test_voucher_listing.py` | quality-check | ✅ Pasó |
| AC-003 | — | Unit | `tests/unit/test_access_key.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_voucher_listing.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_fetch_voucher_listings.py` | quality-check | ✅ Pasó |
| AC-005 | — | Unit | `tests/unit/test_portal_voucher_types.py` | quality-check | ✅ Pasó |
| AC-005 | — | Unit | `tests/unit/test_listing_fetcher_logic.py` | quality-check | ✅ Pasó |
| AC-006 | — | Unit | `tests/unit/test_portal_voucher_types.py` | quality-check | ✅ Pasó |
| AC-006 | — | Unit | `tests/unit/test_fetch_voucher_listings.py` | quality-check | ✅ Pasó |
| AC-007 | — | Unit | `tests/unit/test_portal_voucher_types.py` | quality-check | ✅ Pasó |

## Observaciones y pendientes

- Verificación manual contra el portal real, no ejecutada: valor `0` del día («Todos»), comportamiento tras resolver el captcha y cómo se ve un mes sin comprobantes. El adaptador de `sri_portal/` queda fuera de la cobertura por configuración.
- BR-02, BR-03 y BR-04 también están cubiertas por las pruebas de `FetchVoucherListings` y `parse_listing`.

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=7210e7ab74401be9bab5f161da1f9a566054825d · spec=8b61e06352e86949d9fd4eb838dec5ac40c520bc · generated=2026-11-17 -->
