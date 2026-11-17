# Reporte de cobertura — US-007-descarga-xml-por-clave

**Veredicto:** ⚠️ Aprobado con observaciones
**Fecha:** 2026-11-18 13:25
**Rama:** feature/US-007-descarga-xml-por-clave
**Commit:** 676b755
**Trabajo:** [US-007](./README.md)

## Resumen

Los ocho criterios están cubiertos por pruebas automatizadas que pasan, incluida una prueba de integración con respuestas grabadas del SRI. Las respuestas son sintéticas y nunca se probó contra el web service real, por lo que se aprueba con observaciones.

**Pruebas:** caché fresca de `quality-check` (commit 676b755, 2026-11-18). unit `PASS` · pruebas-integracion `PASS`.

**Cobertura de criterios de aceptación**

| Total | ✅ Cubierto | ⚠️ Parcial | ❌ Sin cubrir |
| ----- | --------- | --------- | ------------ |
| 8     | 8         | 0         | 0            |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | Obtener del web service el XML autorizado de una clave válida, sin iniciar sesión | ✅ Cubierto | Mapeo inferido (la US no tiene test cases). Respuestas grabadas sintéticas; sin web service real. |
| AC-002 | Guardar el XML en `<destino>\<identificación>\<AAAA-MM>\xml\<clave>.xml` con la autorización completa | ✅ Cubierto | Mapeo inferido. |
| AC-003 | `NO_AUTORIZADO` con el estado del SRI; mensaje 80 → `FALTANTE`/`FUERA_DE_RANGO` | ✅ Cubierto | Mapeo inferido. |
| AC-004 | Conservar identificador, mensaje e información adicional del SRI | ✅ Cubierto | Mapeo inferido; se conserva el primer mensaje del SRI. |
| AC-005 | Validar y registrar un XML existente sin consultar; descargar de nuevo si no es válido | ✅ Cubierto | Mapeo inferido. |
| AC-006 | Reintentos (máximo 6, esperas de 1 a 32 s), `FALTANTE` al agotarse, concurrencia limitada | ✅ Cubierto | Mapeo inferido. Se implementaron 6 reintentos (7 intentos): el plan dice «6 intentos». |
| AC-007 | Descargador sin ramas por tipo de comprobante | ✅ Cubierto | Mapeo inferido. |
| AC-008 | Consultas salientes limitadas a la lista blanca | ✅ Cubierto | Mapeo inferido. |

## Matriz de trazabilidad

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | — | Unit | `tests/unit/test_soap_authorization_client.py` | quality-check | ✅ Pasó |
| AC-001 | — | Integration | `tests/integration/test_descarga_xml_sri.py` | quality-check | ✅ Pasó |
| AC-002 | — | Unit | `tests/unit/test_xml_voucher_store.py` | quality-check | ✅ Pasó |
| AC-002 | — | Integration | `tests/integration/test_descarga_xml_sri.py` | quality-check | ✅ Pasó |
| AC-003 | — | Unit | `tests/unit/test_voucher_classification.py` | quality-check | ✅ Pasó |
| AC-003 | — | Integration | `tests/integration/test_descarga_xml_sri.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_voucher_classification.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_download_voucher_xml.py` | quality-check | ✅ Pasó |
| AC-005 | — | Unit | `tests/unit/test_xml_voucher_store.py` | quality-check | ✅ Pasó |
| AC-005 | — | Integration | `tests/integration/test_descarga_xml_sri.py` | quality-check | ✅ Pasó |
| AC-006 | — | Unit | `tests/unit/test_retry_policy.py` | quality-check | ✅ Pasó |
| AC-006 | — | Integration | `tests/integration/test_descarga_xml_sri.py` | quality-check | ✅ Pasó |
| AC-007 | — | Unit | `tests/unit/test_download_voucher_xml.py` | quality-check | ✅ Pasó |
| AC-007 | — | Unit | `tests/unit/test_voucher_classification.py` | quality-check | ✅ Pasó |
| AC-008 | — | Unit | `tests/unit/test_soap_authorization_client.py` | quality-check | ✅ Pasó |
| AC-008 | — | Integration | `tests/integration/test_descarga_xml_sri.py` | quality-check | ✅ Pasó |

## Observaciones y pendientes

- Verificación manual contra el web service real, no ejecutada (LAB-001): las respuestas de `tests/integration/fixtures/soap/` son sintéticas. Sigue abierta la pregunta de LAB-001 sobre comprobantes antiguos.
- BR-02 y BR-04 también están cubiertas: BR-04 por el mes de emisión en la ruta del XML y BR-02 por la reutilización del XML existente.

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=35b8ea512b8a9a2076d755d1ec6d4308370818fd · spec=b9f0ccfa28aa398d707a49f985745ccaa4540575 · generated=2026-11-18 -->
