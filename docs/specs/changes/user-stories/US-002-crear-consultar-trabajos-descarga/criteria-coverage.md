# Cobertura de criterios — US-002-crear-consultar-trabajos-descarga

**Veredicto:** ⚠️ Aprobado con observaciones
**Fecha:** 2026-11-16 19:16
**Rama:** feature/US-002-crear-consultar-trabajos-descarga
**Commit:** 310518c + cambios sin commitear

## Resumen

Pruebas: resultados tomados de la corrida de `quality-check` sobre el árbol actual (unit ✅ Pasó, coverage ✅ Pasó, integración ✅ Pasó). Los 63 casos de prueba están en `Ready`; cada uno se vincula a sus pruebas automatizadas por la marca `@pytest.mark.tc`. Un solo caso queda sin automatizar y deja su criterio en parcial.

| Criterios de aceptación | Cubiertos | Parciales | No cubiertos |
| ----------------------- | --------- | --------- | ------------ |
| 17 | 16 | 1 | 0 |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | POST /v1/downloads con datos válidos DEBE responder 202 con un job_id y dejar el trabajo en estado QUEUED. | ✅ Cubierto | — |
| AC-002 | El sistema DEBE rechazar con 422 e INVALID_PARAMETERS, sin abrir el navegador, una identificación que no sea n… | ✅ Cubierto | — |
| AC-003 | El sistema DEBE rechazar siempre con 422 e INVALID_PARAMETERS una identificación cuyo dígito verificador sea i… | ✅ Cubierto | — |
| AC-004 | El sistema DEBE exigir al menos un tipo de comprobante en voucher_types; si falta, está vacío o repite un tipo… | ✅ Cubierto | — |
| AC-005 | Si ya hay un trabajo en curso, POST /v1/downloads DEBE responder 409 con JOB_IN_PROGRESS, NO DEBE crear otro t… | ✅ Cubierto | — |
| AC-006 | GET /v1/downloads/{job_id} DEBE informar el estado del trabajo, el paso en curso, el mes y el día en proceso, … | ✅ Cubierto | — |
| AC-007 | GET /v1/downloads/{job_id} sobre un job_id inexistente DEBE responder 404 con JOB_NOT_FOUND. | ✅ Cubierto | — |
| AC-008 | El trabajo DEBE recorrer los estados QUEUED, RUNNING, AWAITING_CAPTCHA, COMPLETED, FAILED y CANCELLED según la… | ✅ Cubierto | — |
| AC-009 | Al terminar, el trabajo DEBE informar el resultado según la sección 1.3: COMPLETED con outcome COMPLETED o COM… | ✅ Cubierto | — |
| AC-010 | Un trabajo FAILED DEBE informar en su campo error el code (SRI_CREDENTIALS_REJECTED, SRI_UNAVAILABLE, CAPTCHA_… | ✅ Cubierto | — |
| AC-011 | La clave del SRI DEBE existir solo en memoria durante el trabajo y NO DEBE aparecer en respuestas, logs, bitác… | ✅ Cubierto | — |
| AC-012 | La ejecución del trabajo DEBE delegarse en un puerto de ejecución, de modo que conectar la descarga real o agr… | ✅ Cubierto | — |
| AC-013 | La carpeta de destino de los archivos descargados y la de los logs del bot NO DEBEN pedirse en la API: DEBEN c… | ✅ Cubierto | — |
| AC-014 | Si el date_to cae en el mes actual y es posterior a hoy, el sistema DEBE recortarlo al día actual, no descarga… | ✅ Cubierto | — |
| AC-015 | Los archivos descargados DEBEN ubicarse en <destino>\<identificación>\<AAAA-MM>\ según el mes de emisión y los… | ⚠️ Parcial | TC-056 (bitácora del bot en la carpeta de logs) sin automatizar: la bitácora llega con la descarga real; la creación y escritura de la carpeta de logs sí está probada (TC-046 a TC-048) |
| AC-016 | POST /v1/downloads DEBE aceptar el parámetro opcional download_mode con los valores PENDING (por defecto), FAI… | ✅ Cubierto | — |
| AC-017 | El puerto de ejecución DEBE recibir el modo de descarga con la semántica de la sección 1.3 del SRS: PENDING co… | ✅ Cubierto | — |

## Matriz de trazabilidad

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | TC-001 | API Test | `tests/integration/api/test_ciclo_vida_trabajo.py::test_ciclo_completo_en_cola_en_curso_conflicto_y_completado`; `tests/integration/api/test_crear_trabajo.py::test_un_cuerpo_valido_responde_202_con_el_trabajo_en_queued_y_location` | quality-check | Pasó |
| AC-001 | TC-002 | Unit | `tests/unit/test_download_period.py::test_un_solo_dia_es_un_periodo_valido` | quality-check | Pasó |
| AC-001 | TC-002 | API Test | `tests/integration/api/test_crear_trabajo.py::test_un_solo_dia_se_acepta` | quality-check | Pasó |
| AC-002 | TC-003 | Unit | `tests/unit/test_download_request.py::test_una_identificacion_invalida_se_rechaza`; `tests/unit/test_identification.py::test_identificacion_no_numerica_o_de_longitud_invalida` | quality-check | Pasó |
| AC-002 | TC-003 | API Test | `tests/integration/api/test_crear_trabajo.py::test_una_solicitud_invalida_responde_422_sin_crear_trabajo` | quality-check | Pasó |
| AC-002 | TC-004 | Unit | `tests/unit/test_identification.py::test_ruc_que_no_termina_en_001_se_rechaza` | quality-check | Pasó |
| AC-002 | TC-005 | Unit | `tests/unit/test_download_period.py::test_formato_invalido_o_fecha_inexistente` | quality-check | Pasó |
| AC-002 | TC-005 | API Test | `tests/integration/api/test_crear_trabajo.py::test_una_solicitud_invalida_responde_422_sin_crear_trabajo` | quality-check | Pasó |
| AC-002 | TC-006 | Unit | `tests/unit/test_download_period.py::test_date_from_posterior_a_date_to` | quality-check | Pasó |
| AC-002 | TC-007 | Unit | `tests/unit/test_download_period.py::test_date_from_posterior_a_hoy` | quality-check | Pasó |
| AC-002 | TC-008 | Unit | `tests/unit/test_download_period.py::test_un_rango_de_13_meses_calendario_se_rechaza` | quality-check | Pasó |
| AC-002 | TC-008 | API Test | `tests/integration/api/test_crear_trabajo.py::test_una_solicitud_invalida_responde_422_sin_crear_trabajo` | quality-check | Pasó |
| AC-002 | TC-009 | Unit | `tests/unit/test_download_request.py::test_un_tipo_desconocido_se_rechaza` | quality-check | Pasó |
| AC-002 | TC-009 | API Test | `tests/integration/api/test_crear_trabajo.py::test_una_solicitud_invalida_responde_422_sin_crear_trabajo` | quality-check | Pasó |
| AC-002 | TC-010 | Unit | `tests/unit/test_download_period.py::test_doce_meses_calendario_inclusive_aunque_el_rango_dure_menos_de_un_anio`; `tests/unit/test_download_period.py::test_un_rango_de_12_meses_calendario_termina_hoy_y_se_acepta` | quality-check | Pasó |
| AC-002 | TC-011 | Unit | `tests/unit/test_create_download_job.py::test_una_solicitud_invalida_no_crea_trabajo_ni_invoca_al_programador` | quality-check | Pasó |
| AC-002 | TC-011 | API Test | `tests/integration/api/test_crear_trabajo.py::test_una_solicitud_invalida_responde_422_sin_crear_trabajo` | quality-check | Pasó |
| AC-003 | TC-012 | Unit | `tests/unit/test_identification.py::test_cedula_y_ruc_de_persona_natural_validos` | quality-check | Pasó |
| AC-003 | TC-013 | Unit | `tests/unit/test_download_request.py::test_se_reunen_todas_las_razones_de_rechazo_a_la_vez`; `tests/unit/test_identification.py::test_cedula_o_ruc_natural_con_digito_verificador_invalido` | quality-check | Pasó |
| AC-003 | TC-013 | API Test | `tests/integration/api/test_crear_trabajo.py::test_una_solicitud_invalida_responde_422_sin_crear_trabajo` | quality-check | Pasó |
| AC-003 | TC-014 | Unit | `tests/unit/test_identification.py::test_ruc_de_sociedad_privada_valido` | quality-check | Pasó |
| AC-003 | TC-015 | Unit | `tests/unit/test_identification.py::test_ruc_de_sociedad_publica_valido` | quality-check | Pasó |
| AC-003 | TC-016 | Unit | `tests/unit/test_identification.py::test_ruc_de_sociedad_privada_o_publica_con_digito_invalido` | quality-check | Pasó |
| AC-003 | TC-017 | Unit | `tests/unit/test_identification.py::test_tercer_digito_7_u_8_no_corresponde_a_ningun_tipo` | quality-check | Pasó |
| AC-004 | TC-018 | Unit | `tests/unit/test_download_request.py::test_acepta_uno_o_varios_tipos_distintos_y_los_conserva_en_orden` | quality-check | Pasó |
| AC-004 | TC-018 | API Test | `tests/integration/api/test_consultar_trabajo.py::test_un_trabajo_en_cola_informa_estado_rango_y_progreso_inicial` | quality-check | Pasó |
| AC-004 | TC-019 | Unit | `tests/unit/test_download_request.py::test_los_tipos_son_obligatorios_y_no_hay_valor_por_defecto` | quality-check | Pasó |
| AC-004 | TC-019 | API Test | `tests/integration/api/test_crear_trabajo.py::test_un_cuerpo_sin_voucher_types_responde_422_y_no_asume_todos` | quality-check | Pasó |
| AC-004 | TC-020 | Unit | `tests/unit/test_download_request.py::test_un_tipo_repetido_se_rechaza` | quality-check | Pasó |
| AC-004 | TC-021 | Unit | `tests/unit/test_download_request.py::test_acepta_los_seis_codigos_del_catalogo` | quality-check | Pasó |
| AC-005 | TC-022 | API Test | `tests/integration/api/test_ciclo_vida_trabajo.py::test_ciclo_completo_en_cola_en_curso_conflicto_y_completado`; `tests/integration/api/test_crear_trabajo.py::test_con_un_trabajo_activo_responde_409_con_su_avance_y_el_ruc_oculto` | quality-check | Pasó |
| AC-005 | TC-023 | API Test | `tests/integration/api/test_crear_trabajo.py::test_con_un_trabajo_activo_responde_409_con_su_avance_y_el_ruc_oculto` | quality-check | Pasó |
| AC-005 | TC-024 | API Test | `tests/integration/api/test_crear_trabajo.py::test_un_trabajo_en_cola_tambien_responde_409` | quality-check | Pasó |
| AC-005 | TC-025 | Unit | `tests/unit/test_create_download_job.py::test_un_trabajo_terminado_libera_el_turno`; `tests/unit/test_in_memory_job_repository.py::test_un_trabajo_terminado_libera_el_turno_y_sigue_consultable` | quality-check | Pasó |
| AC-005 | TC-025 | API Test | `tests/integration/api/test_crear_trabajo.py::test_un_trabajo_terminado_libera_el_turno` | quality-check | Pasó |
| AC-006 | TC-026 | API Test | `tests/integration/api/test_ciclo_vida_trabajo.py::test_ciclo_completo_en_cola_en_curso_conflicto_y_completado`; `tests/integration/api/test_consultar_trabajo.py::test_un_trabajo_en_cola_informa_estado_rango_y_progreso_inicial` (+1) | quality-check | Pasó |
| AC-006 | TC-027 | API Test | `tests/integration/api/test_consultar_trabajo.py::test_un_trabajo_en_cola_informa_estado_rango_y_progreso_inicial` | quality-check | Pasó |
| AC-006 | TC-028 | Unit | `tests/unit/test_progress_estimator.py::test_a_partir_de_cinco_claves_la_estimacion_usa_el_ritmo_del_trabajo` | quality-check | Pasó |
| AC-006 | TC-028 | API Test | `tests/integration/api/test_consultar_trabajo.py::test_la_estimacion_es_nula_hasta_cinco_claves_procesadas` | quality-check | Pasó |
| AC-007 | TC-029 | API Test | `tests/integration/api/test_consultar_trabajo.py::test_un_job_id_inexistente_responde_404_job_not_found` | quality-check | Pasó |
| AC-007 | TC-030 | API Test | `tests/integration/api/test_consultar_trabajo.py::test_un_job_id_que_no_es_uuid_responde_404_job_not_found` | quality-check | Pasó |
| AC-008 | TC-031 | Unit | `tests/unit/test_download_job.py::test_ciclo_queued_running_completed`; `tests/unit/test_download_job.py::test_queued_puede_cancelarse_sin_hora_de_inicio` (+1) | quality-check | Pasó |
| AC-008 | TC-032 | Unit | `tests/unit/test_download_job.py::test_captcha_pasa_a_awaiting_captcha_y_vuelve_a_running`; `tests/unit/test_run_download_job.py::test_el_runner_informa_el_progreso_y_el_captcha_por_el_reportero` | quality-check | Pasó |
| AC-008 | TC-033 | Unit | `tests/unit/test_download_job.py::test_running_pasa_a_failed_con_su_error` | quality-check | Pasó |
| AC-008 | TC-034 | Unit | `tests/unit/test_download_job.py::test_un_estado_final_no_admite_transiciones` | quality-check | Pasó |
| AC-009 | TC-035 | Unit | `tests/unit/test_get_download_job.py::test_un_trabajo_terminado_sigue_consultable_con_su_resumen` | quality-check | Pasó |
| AC-009 | TC-035 | API Test | `tests/integration/api/test_ciclo_vida_trabajo.py::test_ciclo_completo_en_cola_en_curso_conflicto_y_completado`; `tests/integration/api/test_consultar_trabajo.py::test_un_trabajo_completado_informa_outcome_y_resumen` | quality-check | Pasó |
| AC-009 | TC-036 | Unit | `tests/unit/test_download_job.py::test_outcome_completed_with_missing_si_hay_claves_faltantes`; `tests/unit/test_run_download_job.py::test_con_claves_faltantes_el_resultado_es_completed_with_missing` | quality-check | Pasó |
| AC-009 | TC-036 | API Test | `tests/integration/api/test_ciclo_vida_trabajo.py::test_un_ejecutor_que_deja_claves_faltantes_termina_completed_with_missing` | quality-check | Pasó |
| AC-009 | TC-037 | Unit | `tests/unit/test_download_job.py::test_resumen_sin_claves_deja_outcome_completed` | quality-check | Pasó |
| AC-009 | TC-038 | Unit | `tests/unit/test_download_job.py::test_outcome_y_error_solo_existen_en_su_estado` | quality-check | Pasó |
| AC-009 | TC-038 | API Test | `tests/integration/api/test_consultar_trabajo.py::test_un_trabajo_en_cola_informa_estado_rango_y_progreso_inicial` | quality-check | Pasó |
| AC-010 | TC-039 | Unit | `tests/unit/test_run_download_job.py::test_un_error_inesperado_del_runner_es_internal_error_sin_exponer_el_detalle`; `tests/unit/test_run_download_job.py::test_un_fallo_del_runner_deja_el_trabajo_failed_con_su_codigo_y_mensaje` | quality-check | Pasó |
| AC-010 | TC-039 | API Test | `tests/integration/api/test_ciclo_vida_trabajo.py::test_un_error_inesperado_del_ejecutor_se_informa_como_internal_error`; `tests/integration/api/test_ciclo_vida_trabajo.py::test_un_trabajo_fallido_informa_su_codigo_y_su_mensaje_y_libera_el_turno` (+1) | quality-check | Pasó |
| AC-010 | TC-040 | Unit | `tests/unit/test_download_job.py::test_outcome_y_error_solo_existen_en_su_estado` | quality-check | Pasó |
| AC-011 | TC-041 | API Test | `tests/integration/api/test_clave_no_se_filtra.py::test_la_clave_no_aparece_en_respuestas_logs_ni_archivos_con_un_trabajo_exitoso`; `tests/integration/api/test_clave_no_se_filtra.py::test_la_clave_no_aparece_si_el_ejecutor_falla_con_un_mensaje_que_la_contiene` (+2) | quality-check | Pasó |
| AC-011 | TC-042 | Integration | `tests/integration/api/test_clave_no_se_filtra.py::test_la_clave_no_aparece_en_respuestas_logs_ni_archivos_con_un_trabajo_exitoso` | quality-check | Pasó |
| AC-011 | TC-043 | Unit | `tests/unit/test_download_job.py::test_el_error_de_un_trabajo_fallido_no_repite_la_clave`; `tests/unit/test_download_job.py::test_la_clave_se_descarta_al_llegar_a_un_estado_final` (+1) | quality-check | Pasó |
| AC-012 | TC-044 | Unit | `tests/unit/test_run_download_job.py::test_cambiar_el_ejecutor_no_modifica_el_ciclo_de_vida` | quality-check | Pasó |
| AC-012 | TC-044 | API Test | `tests/integration/api/test_ciclo_vida_trabajo.py::test_cambiar_el_ejecutor_no_modifica_los_endpoints_ni_el_ciclo_de_vida` | quality-check | Pasó |
| AC-012 | TC-045 | Unit | `tests/unit/test_arquitectura_ejecutor.py::test_endpoints_y_casos_de_uso_no_importan_la_infraestructura` | quality-check | Pasó |
| AC-013 | TC-046 | Integration | `tests/unit/test_main.py::test_main_con_carpetas_por_argumento_prevalecen_sobre_el_entorno` | quality-check | Pasó |
| AC-013 | TC-047 | Integration | `tests/unit/test_main.py::test_main_crea_las_carpetas_que_no_existen` | quality-check | Pasó |
| AC-013 | TC-048 | Integration | `tests/integration/test_arranque_carpetas.py::test_el_proceso_termina_con_codigo_1_y_un_mensaje_en_espanol`; `tests/unit/test_main.py::test_main_con_carpeta_no_escribible_devuelve_1_sin_arrancar_el_servidor` | quality-check | Pasó |
| AC-013 | TC-049 | API Test | `tests/integration/api/test_crear_trabajo.py::test_un_campo_desconocido_como_output_dir_responde_422` | quality-check | Pasó |
| AC-014 | TC-050 | Unit | `tests/unit/test_create_download_job.py::test_el_rango_efectivo_se_recorta_a_hoy_segun_el_reloj`; `tests/unit/test_download_period.py::test_date_to_en_el_mes_actual_se_recorta_a_hoy` | quality-check | Pasó |
| AC-014 | TC-050 | API Test | `tests/integration/api/test_crear_trabajo.py::test_el_date_to_del_mes_actual_se_recorta_a_hoy_en_la_respuesta` | quality-check | Pasó |
| AC-014 | TC-051 | Unit | `tests/unit/test_download_period.py::test_date_to_igual_a_hoy_no_se_recorta` | quality-check | Pasó |
| AC-014 | TC-052 | Unit | `tests/unit/test_download_period.py::test_un_mes_futuro_se_rechaza_sin_recortar` | quality-check | Pasó |
| AC-014 | TC-052 | API Test | `tests/integration/api/test_crear_trabajo.py::test_una_solicitud_invalida_responde_422_sin_crear_trabajo` | quality-check | Pasó |
| AC-014 | TC-053 | Unit | `tests/unit/test_get_download_job.py::test_el_rango_efectivo_no_cambia_si_pasa_la_medianoche` | quality-check | Pasó |
| AC-015 | TC-054 | Unit | `tests/unit/test_output_layout.py::test_la_carpeta_del_mes_es_destino_identificacion_y_mes` | quality-check | Pasó |
| AC-015 | TC-055 | Unit | `tests/unit/test_output_layout.py::test_cada_mes_de_emision_tiene_su_propia_carpeta` | quality-check | Pasó |
| AC-015 | TC-056 | Integration | — | — | No cubierto |
| AC-016 | TC-057 | Unit | `tests/unit/test_download_request.py::test_el_modo_ausente_es_pending` | quality-check | Pasó |
| AC-016 | TC-057 | API Test | `tests/integration/api/test_consultar_trabajo.py::test_el_trabajo_informa_el_modo_de_descarga_usado` | quality-check | Pasó |
| AC-016 | TC-058 | Unit | `tests/unit/test_download_request.py::test_los_tres_modos_validos_se_aceptan` | quality-check | Pasó |
| AC-016 | TC-058 | API Test | `tests/integration/api/test_consultar_trabajo.py::test_el_trabajo_informa_el_modo_de_descarga_usado` | quality-check | Pasó |
| AC-016 | TC-059 | Unit | `tests/unit/test_download_request.py::test_un_modo_no_reconocido_se_rechaza_y_distingue_mayusculas` | quality-check | Pasó |
| AC-016 | TC-059 | API Test | `tests/integration/api/test_crear_trabajo.py::test_una_solicitud_invalida_responde_422_sin_crear_trabajo` | quality-check | Pasó |
| AC-016 | TC-060 | Unit | `tests/unit/test_download_request.py::test_un_modo_no_reconocido_se_rechaza_y_distingue_mayusculas` | quality-check | Pasó |
| AC-016 | TC-061 | Unit | `tests/unit/test_download_request.py::test_el_modo_ausente_es_pending` | quality-check | Pasó |
| AC-017 | TC-062 | Unit | `tests/unit/test_run_download_job.py::test_el_ejecutor_recibe_el_modo_solicitado_o_pending_si_se_omite` | quality-check | Pasó |
| AC-017 | TC-062 | API Test | `tests/integration/api/test_ciclo_vida_trabajo.py::test_el_puerto_de_ejecucion_recibe_el_modo_solicitado_o_pending_si_se_omite` | quality-check | Pasó |
| AC-017 | TC-063 | Unit | `tests/unit/test_run_download_job.py::test_el_ejecutor_recibe_el_modo_solicitado_o_pending_si_se_omite` | quality-check | Pasó |

## Observaciones y pendientes

- Los casos de tipo `Integration` de TC-046 y TC-047 (carpetas por entorno o argumento y creación al arrancar) se cubren con las pruebas de `main` en `tests/unit/test_main.py`, que usan carpetas reales en `tmp_path` y el sistema de archivos real.
- TC-056 queda pendiente hasta que exista la bitácora del bot (historias de descarga real); entonces corresponde una prueba que verifique que se escribe en la carpeta de logs configurada.

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=ce36670420364834998cde961eecd06f9b29fbf6 · spec=e9966681ba0a07da6a9cdc979c0c6f60a6965f9b · generated=2026-11-16 -->
