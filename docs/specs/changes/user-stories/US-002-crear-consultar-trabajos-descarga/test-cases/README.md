# Casos de prueba — US-002: Crear y consultar trabajos de descarga

| TC | Perspectiva | Tipo de prueba | Estado | Prioridad | Criterio de aceptación |
|----|-------------|----------------|--------|-----------|------------------------|
| [TC-001](./TC-001-post-valido-responde-202-queued-happy.md) | Happy Path | API Test | Ready | Alta | AC-001 |
| [TC-002](./TC-002-post-un-solo-dia-aceptado-limite.md) | Boundary | Unit, API Test | Ready | Media | AC-001 |
| [TC-003](./TC-003-identificacion-no-numerica-o-longitud-invalida-error.md) | Error | Unit, API Test | Ready | Alta | AC-002 |
| [TC-004](./TC-004-ruc-sin-terminacion-001-error.md) | Error | Unit | Ready | Media | AC-002 |
| [TC-005](./TC-005-fecha-formato-invalido-o-inexistente-error.md) | Error | Unit, API Test | Ready | Alta | AC-002 |
| [TC-006](./TC-006-date-from-posterior-a-date-to-error.md) | Error | Unit | Ready | Media | AC-002 |
| [TC-007](./TC-007-date-from-posterior-a-hoy-error.md) | Error | Unit | Ready | Media | AC-002 |
| [TC-008](./TC-008-rango-mayor-a-12-meses-error.md) | Error | Unit, API Test | Ready | Alta | AC-002 |
| [TC-009](./TC-009-tipo-de-comprobante-desconocido-error.md) | Error | Unit, API Test | Ready | Media | AC-002 |
| [TC-010](./TC-010-rango-de-12-meses-exactos-aceptado-limite.md) | Boundary | Unit | Ready | Media | AC-002 |
| [TC-011](./TC-011-rechazo-no-invoca-el-puerto-de-ejecucion-error.md) | Error | Unit, API Test | Ready | Alta | AC-002 |
| [TC-012](./TC-012-cedula-y-ruc-persona-natural-validos-happy.md) | Happy Path | Unit | Ready | Alta | AC-003 |
| [TC-013](./TC-013-cedula-o-ruc-natural-digito-verificador-invalido-error.md) | Error | Unit, API Test | Ready | Alta | AC-003 |
| [TC-014](./TC-014-ruc-sociedad-privada-valido-happy.md) | Happy Path | Unit | Ready | Media | AC-003 |
| [TC-015](./TC-015-ruc-sociedad-publica-valido-happy.md) | Happy Path | Unit | Ready | Media | AC-003 |
| [TC-016](./TC-016-ruc-sociedad-privada-o-publica-digito-invalido-error.md) | Error | Unit | Ready | Media | AC-003 |
| [TC-017](./TC-017-tercer-digito-7-u-8-no-corresponde-a-ningun-tipo-limite.md) | Boundary | Unit | Ready | Baja | AC-003 |
| [TC-018](./TC-018-voucher-types-uno-o-varios-validos-happy.md) | Happy Path | Unit, API Test | Ready | Alta | AC-004 |
| [TC-019](./TC-019-voucher-types-ausente-o-vacio-error.md) | Error | Unit, API Test | Ready | Alta | AC-004 |
| [TC-020](./TC-020-voucher-types-con-tipo-repetido-error.md) | Error | Unit | Ready | Media | AC-004 |
| [TC-021](./TC-021-voucher-types-los-seis-codigos-del-catalogo-limite.md) | Boundary | Unit | Ready | Baja | AC-004 |
| [TC-022](./TC-022-post-con-trabajo-en-curso-responde-409-error.md) | Error | API Test | Ready | Alta | AC-005 |
| [TC-023](./TC-023-409-incluye-avance-con-ruc-parcialmente-oculto-error.md) | Error | API Test | Ready | Alta | AC-005 |
| [TC-024](./TC-024-trabajo-queued-cuenta-como-en-curso-limite.md) | Boundary | API Test | Ready | Media | AC-005 |
| [TC-025](./TC-025-trabajo-terminado-libera-el-turno-limite.md) | Boundary | Unit, API Test | Ready | Alta | AC-005 |
| [TC-026](./TC-026-get-informa-estado-progreso-y-tiempos-happy.md) | Happy Path | API Test | Ready | Alta | AC-006 |
| [TC-027](./TC-027-get-queued-sin-hora-de-inicio-limite.md) | Boundary | API Test | Ready | Media | AC-006 |
| [TC-028](./TC-028-get-estimacion-nula-hasta-cinco-claves-procesadas-limite.md) | Boundary | Unit, API Test | Ready | Media | AC-006 |
| [TC-029](./TC-029-get-job-inexistente-responde-404-error.md) | Error | API Test | Ready | Alta | AC-007 |
| [TC-030](./TC-030-get-job-id-con-formato-no-uuid-responde-404-limite.md) | Boundary | API Test | Ready | Baja | AC-007 |
| [TC-031](./TC-031-ciclo-queued-running-completed-happy.md) | Happy Path | Unit | Ready | Alta | AC-008 |
| [TC-032](./TC-032-ciclo-con-captcha-vuelve-a-running-happy.md) | Happy Path | Unit | Ready | Media | AC-008 |
| [TC-033](./TC-033-ciclo-running-a-failed-error.md) | Error | Unit | Ready | Media | AC-008 |
| [TC-034](./TC-034-estado-final-no-admite-transiciones-error.md) | Error | Unit | Ready | Alta | AC-008 |
| [TC-035](./TC-035-completed-con-resumen-de-claves-y-rutas-happy.md) | Happy Path | Unit, API Test | Ready | Alta | AC-009 |
| [TC-036](./TC-036-completed-with-missing-lista-los-faltantes-happy.md) | Happy Path | Unit, API Test | Ready | Alta | AC-009 |
| [TC-037](./TC-037-resumen-sin-claves-totales-en-cero-limite.md) | Boundary | Unit | Ready | Media | AC-009 |
| [TC-038](./TC-038-outcome-nulo-fuera-de-completed-limite.md) | Boundary | Unit, API Test | Ready | Baja | AC-009 |
| [TC-039](./TC-039-failed-informa-codigo-y-mensaje-en-espanol-error.md) | Error | Unit, API Test | Ready | Alta | AC-010 |
| [TC-040](./TC-040-failed-error-nulo-fuera-de-failed-limite.md) | Boundary | Unit | Ready | Baja | AC-010 |
| [TC-041](./TC-041-clave-no-aparece-en-ninguna-respuesta-happy.md) | Happy Path | API Test | Ready | Alta | AC-011 |
| [TC-042](./TC-042-clave-no-aparece-en-logs-ni-en-disco-happy.md) | Happy Path | Integration | Ready | Alta | AC-011 |
| [TC-043](./TC-043-clave-se-descarta-al-llegar-a-estado-final-limite.md) | Boundary | Unit | Ready | Alta | AC-011 |
| [TC-044](./TC-044-cambiar-el-ejecutor-no-modifica-endpoints-ni-ciclo-happy.md) | Happy Path | Unit, API Test | Ready | Alta | AC-012 |
| [TC-045](./TC-045-la-interfaz-no-depende-de-ejecutores-concretos-happy.md) | Happy Path | Unit | Ready | Media | AC-012 |
| [TC-046](./TC-046-carpetas-se-leen-del-entorno-o-argumento-happy.md) | Happy Path | Integration | Ready | Alta | AC-013 |
| [TC-047](./TC-047-carpeta-inexistente-se-crea-al-arrancar-limite.md) | Boundary | Integration | Ready | Media | AC-013 |
| [TC-048](./TC-048-carpeta-no-creable-o-no-escribible-impide-arrancar-error.md) | Error | Integration | Ready | Alta | AC-013 |
| [TC-049](./TC-049-campos-de-carpeta-en-la-peticion-se-rechazan-error.md) | Error | API Test | Ready | Media | AC-013 |
| [TC-050](./TC-050-date-to-en-mes-actual-se-recorta-a-hoy-happy.md) | Happy Path | Unit, API Test | Ready | Alta | AC-014 |
| [TC-051](./TC-051-date-to-igual-a-hoy-no-se-recorta-limite.md) | Boundary | Unit | Ready | Media | AC-014 |
| [TC-052](./TC-052-date-to-en-mes-futuro-se-rechaza-error.md) | Error | Unit, API Test | Ready | Alta | AC-014 |
| [TC-053](./TC-053-rango-efectivo-no-cambia-tras-medianoche-limite.md) | Boundary | Unit | Ready | Media | AC-014 |
| [TC-054](./TC-054-archivos-se-ubican-por-identificacion-y-mes-de-emision-happy.md) | Happy Path | Unit | Ready | Alta | AC-015 |
| [TC-055](./TC-055-comprobante-de-fin-de-mes-va-a-su-propio-mes-limite.md) | Boundary | Unit | Ready | Media | AC-015 |
| [TC-056](./TC-056-logs-del-bot-van-en-la-carpeta-de-logs-configurada-happy.md) | Happy Path | Integration | Ready | Media | AC-015 |
| [TC-057](./TC-057-download-mode-ausente-se-informa-como-pending-happy.md) | Happy Path | Unit, API Test | Ready | Alta | AC-016 |
| [TC-058](./TC-058-download-mode-valores-validos-se-informan-happy.md) | Happy Path | Unit, API Test | Ready | Media | AC-016 |
| [TC-059](./TC-059-download-mode-no-reconocido-error.md) | Error | Unit, API Test | Ready | Alta | AC-016 |
| [TC-060](./TC-060-download-mode-distingue-mayusculas-limite.md) | Boundary | Unit | Ready | Media | AC-016 |
| [TC-061](./TC-061-download-mode-nulo-equivale-a-pending-limite.md) | Boundary | Unit | Ready | Baja | AC-016 |
| [TC-062](./TC-062-el-puerto-recibe-el-modo-solicitado-happy.md) | Happy Path | Unit, API Test | Ready | Alta | AC-017 |
| [TC-063](./TC-063-modo-omitido-llega-al-puerto-como-pending-limite.md) | Boundary | Unit | Ready | Media | AC-017 |
