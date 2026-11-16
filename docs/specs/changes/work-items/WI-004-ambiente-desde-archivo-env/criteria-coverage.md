# Cobertura de criterios — WI-004-ambiente-desde-archivo-env

**Veredicto:** ✅ Aprobado
**Fecha:** 2026-11-16 18:35
**Rama:** feature/WI-004-ambiente-desde-archivo-env
**Commit:** d3ea92f + cambios sin commitear

## Resumen

Pruebas: resultados tomados de la corrida de `quality-check` sobre el commit d3ea92f (unit ✅ Pasó, coverage ✅ Pasó, integración ✅ Pasó) sobre el árbol con la prueba de AC-006. El WI no tiene casos de prueba `TC-XXX`; la evidencia son las pruebas automatizadas del repositorio. Los seis criterios están cubiertos; AC-006 (documentación) se cubre con una prueba estática de los textos.

| Criterios de aceptación | Cubiertos | Parciales | No cubiertos |
| ----------------------- | --------- | --------- | ------------ |
| 6 | 6 | 0 | 0 |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | Leer `SRI_DESCARGAS_ENV` de `ambiente.env` | ✅ Cubierto | Mapeo inferido desde las pruebas, sin TC documentado |
| AC-002 | El entorno del proceso prevalece | ✅ Cubierto | Mapeo inferido |
| AC-003 | Variable ausente: error en español y sin ambiente por defecto | ✅ Cubierto | Mapeo inferido |
| AC-004 | Valor inválido: error con valores válidos | ✅ Cubierto | Mapeo inferido |
| AC-005 | `ambiente.env` versionado, único y no ignorado | ✅ Cubierto | Mapeo inferido |
| AC-006 | Documentación y encabezados reflejan el cambio | ✅ Cubierto | Mapeo inferido; verifica que cada documento mencione `ambiente.env` y no presente `dev` como ambiente por defecto |

## Matriz de trazabilidad

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | — | Unit | `tests/unit/test_app_settings.py::test_el_ambiente_se_toma_del_archivo_ambiente_si_no_esta_en_el_entorno` | quality-check | Pasó |
| AC-002 | — | Unit | `tests/unit/test_app_settings.py::test_el_entorno_del_proceso_prevalece_sobre_el_ambiente_del_archivo` | quality-check | Pasó |
| AC-003 | — | Unit | `tests/unit/test_app_settings.py::test_ambiente_sin_definir_nombra_la_variable_donde_definirla_y_los_valores`, `::test_el_codigo_no_define_un_ambiente_por_defecto` | quality-check | Pasó |
| AC-004 | — | Unit | `tests/unit/test_app_settings.py::test_ambiente_desconocido_nombra_la_variable_y_los_valores_validos`, `::test_la_variable_de_ambiente_ignora_mayusculas_y_espacios` | quality-check | Pasó |
| AC-005 | — | Unit | `tests/unit/test_config_repository_rules.py::test_dotenv_local_esta_ignorado_y_la_plantilla_de_laboratorio_no` | quality-check | Pasó |
| AC-006 | — | Unit | `tests/unit/test_config_repository_rules.py::test_la_documentacion_indica_que_el_ambiente_se_elige_en_ambiente_env` (8 documentos) | quality-check | Pasó |

<!-- coverage-verify:verdict=APPROVED · fingerprint=6217513d4a55e8654ec16272c316ca7956571e6d · spec=48032ab1b1c77fa6cee5c5885e1f8ceb8057df86 · generated=2026-11-16 -->
