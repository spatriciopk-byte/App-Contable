# Reporte de cobertura — WI-003-lista-blanca-cors-hosts-dominios

**Veredicto:** ⚠️ Aprobado con observaciones
**Fecha:** 2026-11-16 19:50
**Rama:** feature/WI-003-lista-blanca-cors-hosts-dominios
**Commit:** 6408fe6
**Trabajo:** [WI-003](./README.md)

## Resumen

Los 13 criterios de aceptación tienen caso de prueba y artefacto que los valida, y todas las pruebas automatizadas pasaron. El veredicto lleva observaciones porque AC-010 se apoya en un caso `Manual` por diseño (TC-020) y porque varias filas `Integration` se ejecutan en la suite `unit`.

**Pruebas:** caché fresca de `quality-check` (commit 6408fe6, 2026-11-16). unit `PASS` · coverage `PASS` · pruebas-integracion `PASS`.

**Cobertura de criterios de aceptación**

| Total | ✅ Cubierto | ⚠️ Parcial | ❌ No cubierto |
| ----- | ----------- | ---------- | -------------- |
| 13    | 13          | 0          | 0              |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | CORS solo para los orígenes de `allowed_origins`; lista vacía = ninguno | ✅ Cubierto | — |
| AC-002 | `Host` fuera de `allowed_hosts` → 400 `HOST_NOT_ALLOWED` en el formato único | ✅ Cubierto | — |
| AC-003 | Guardián de URLs salientes y cliente httpx que bloquea y registra | ✅ Cubierto | Las filas Integration de TC-006 se ejecutan con `respx` en la suite de integración; las unitarias, en `unit`. |
| AC-004 | Cambiar una lista solo exige editar el archivo y reiniciar | ✅ Cubierto | La fila Integration de TC-010 se verifica recargando el archivo en la suite `unit`, sin reiniciar un proceso real. |
| AC-005 | Lectura por puerto y adaptador; sin `tomllib` en dominio ni aplicación | ✅ Cubierto | — |
| AC-006 | Archivo ausente o inválido termina el arranque con código 1 | ✅ Cubierto | La fila Integration de TC-012 se cubre con `main()` (suite `unit`), sin arrancar un proceso real. |
| AC-007 | Listas por ambiente versionadas con valores seguros y comentarios (incluido el de CORS) | ✅ Cubierto | — |
| AC-008 | Manual, contrato y OpenAPI documentan las listas y el error | ✅ Cubierto | — |
| AC-009 | ADR-011 y estándares con criterios verificables | ✅ Cubierto | — |
| AC-010 | La batería de calidad pasa con cobertura ≥ 80 % | ✅ Cubierto | Cobertura apoyada en TC-020 `Manual` (por diseño); el resultado lo respalda la corrida de `quality-check`. |
| AC-011 | El host de escucha debe figurar en `allowed_hosts` | ✅ Cubierto | La fila Integration de TC-022 se cubre con `main()` (suite `unit`). |
| AC-012 | Host, puerto y lista sin valores por defecto; archivos `.env.<ambiente>` | ✅ Cubierto | — |
| AC-013 | Archivos de ambiente versionados sin secretos; plantilla de laboratorio aparte | ✅ Cubierto | — |

## Matriz de trazabilidad

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | TC-001 | API Test | `tests/integration/api/test_cr009_cors_solo_origenes_listados.py` | quality-check | ✅ PASS |
| AC-001 | TC-002 | API Test | `tests/integration/api/test_cr009_cors_solo_origenes_listados.py` | quality-check | ✅ PASS |
| AC-002 | TC-003 | API Test | `tests/integration/api/test_cr008_host_no_permitido.py` | quality-check | ✅ PASS |
| AC-002 | TC-004 | API Test | `tests/integration/api/test_cr008_host_no_permitido.py` | quality-check | ✅ PASS |
| AC-003 | TC-005 | Unit | `tests/unit/test_outbound_url_guard.py` | quality-check | ✅ PASS |
| AC-003 | TC-006 | Unit | `tests/unit/test_outbound_url_guard.py` | quality-check | ✅ PASS |
| AC-003 | TC-006 | Integration | `tests/integration/test_guarded_http_client.py` | quality-check | ✅ PASS |
| AC-003 | TC-007 | Unit | `tests/unit/test_outbound_url_guard.py` | quality-check | ✅ PASS |
| AC-003 | TC-008 | Integration | `tests/integration/test_guarded_http_client.py` | quality-check | ✅ PASS |
| AC-003 | TC-009 | Unit | `tests/unit/test_outbound_url_guard.py` | quality-check | ✅ PASS |
| AC-004 | TC-010 | Integration | `tests/unit/test_toml_allowlist_provider.py` | quality-check | ✅ PASS |
| AC-005 | TC-011 | Unit | `tests/unit/test_config_repository_rules.py` | quality-check | ✅ PASS |
| AC-006 | TC-012 | Unit | `tests/unit/test_toml_allowlist_provider.py` | quality-check | ✅ PASS |
| AC-006 | TC-012 | Integration | `tests/unit/test_main.py` | quality-check | ✅ PASS |
| AC-006 | TC-013 | Unit | `tests/unit/test_allowlist.py` | quality-check | ✅ PASS |
| AC-006 | TC-014 | Unit | `tests/unit/test_allowlist.py` | quality-check | ✅ PASS |
| AC-006 | TC-015 | Unit | `tests/unit/test_toml_allowlist_provider.py` | quality-check | ✅ PASS |
| AC-007 | TC-016 | Unit | `tests/unit/test_toml_allowlist_provider.py` | quality-check | ✅ PASS |
| AC-007 | TC-017 | Unit | `tests/unit/test_toml_allowlist_provider.py` | quality-check | ✅ PASS |
| AC-007 | TC-030 | Unit | `tests/unit/test_toml_allowlist_provider.py` | quality-check | ✅ PASS |
| AC-008 | TC-018 | Integration | `tests/integration/api/test_configuracion_documentada.py` | quality-check | ✅ PASS |
| AC-009 | TC-019 | Unit | `tests/unit/test_config_repository_rules.py` | quality-check | ✅ PASS |
| AC-010 | TC-020 | Manual | `test-cases/TC-020-ac010-bateria-de-calidad-completa-happy.md` | Manual | — N/A |
| AC-011 | TC-021 | Unit | `tests/unit/test_main.py` | quality-check | ✅ PASS |
| AC-011 | TC-022 | Unit | `tests/unit/test_main.py` | quality-check | ✅ PASS |
| AC-011 | TC-022 | Integration | `tests/unit/test_main.py` | quality-check | ✅ PASS |
| AC-011 | TC-023 | Unit | `tests/unit/test_main.py` | quality-check | ✅ PASS |
| AC-012 | TC-024 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-012 | TC-025 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-012 | TC-026 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-012 | TC-027 | Unit | `tests/unit/test_app_settings.py` | quality-check | ✅ PASS |
| AC-012 | TC-028 | Unit | `tests/unit/test_config_repository_rules.py` | quality-check | ✅ PASS |
| AC-013 | TC-029 | Unit | `tests/unit/test_config_repository_rules.py` | quality-check | ✅ PASS |

## Observaciones y pendientes

- Los casos TC-005, TC-009 y TC-010 de WI-002 (valores por defecto en la clase, literales y `.env.ejemplo`) y TC-016 y TC-017 (host local) quedan obsoletos por AC-011, AC-012 y AC-013 de este WI; sus pruebas ya se reemplazaron, pero los casos siguen `Ready` en WI-002 y deben marcarse `Obsolete` con `/test-define`.
- Las pruebas de este WI llevan el marcador `WI-003/TC-0XX` (y `TC-0XX` donde cubren casos de US-001).

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=d8668655f47e76d71e9410f44e15aa0f865d1a2d · spec=7e977fae7414eafaff1915a6dd9d605d3db3dd09 · generated=2026-11-16 -->
