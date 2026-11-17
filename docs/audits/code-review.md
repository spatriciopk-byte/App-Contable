# Code Review — US-008-ejecutor-real-conciliacion

**Veredicto:** ✅ Aprobado — sin hallazgos bloqueantes; observaciones menores y un riesgo operativo a vigilar.
**Fecha:** 2026-11-18 20:20
**Rama:** feature/US-008-ejecutor-real-conciliacion
**Commit:** 79fa0c9
**Modo:** default
**Diff:** main @b2ddc81 — 51 archivos, +2499/−91 líneas (incluye pruebas, configuración, documentación y especificaciones)

## Resumen

Se revisó el diff de la rama contra `main`: estado de claves por cliente, selección por modo, conciliación, `RealJobRunner`, su composición en `create_app` con la nueva configuración (`SRI_DESCARGAS_RUNNER` y `SRI_DESCARGAS_PROFILES_DIR`) y la documentación de la API. El diseño respeta las capas y la intención de la US-008. Durante la implementación se corrigieron dos desajustes con el contrato (motivos de `MISSING` en inglés según MD-005 y el resumen parcial de un trabajo `FAILED`).

## Intención detectada

[US-008](../specs/changes/user-stories/US-008-ejecutor-real-conciliacion/README.md): ejecutar los trabajos de verdad (sesión, listado, XML y conciliación) detrás del puerto `JobRunner` sin tocar los endpoints, conservar el simulado, reanudar por clave según el modo, informar el resumen en cualquier estado final y cerrar el navegador ante cancelaciones y errores de escritura, sin guardar la clave del SRI (ADR-007, ADR-009).

## Hallazgos

Leyenda de severidad: `🔴` Crítico · `🟠` Mayor · `🟡` Menor · `💡` Sugerencia · `✅` Limpio.

### Análisis semántico (intención)

✅ Limpio en lo esencial: AC-001 a AC-009 y BR-01, BR-02 y BR-04 se implementan; el navegador se cierra antes de descargar los XML, cada clave guarda su estado en cuanto termina, un reintento no abre el portal ni usa la clave del SRI y `FAILED` conserva el resumen de lo procesado.

- 🟡 `[ISO-25010: Adecuación funcional]` `ALL` no fuerza una nueva consulta — **Qué:** el modo `ALL` selecciona también las claves `DOWNLOADED`, pero `DownloadVoucherXml` reutiliza el XML guardado si es válido, sin consultar. **Por qué:** el SRS-001 dice «todas las válidas» sin aclarar si se vuelve a consultar. **Impacto:** `ALL` no refresca un XML válido ya guardado. **Sugerencia:** confirmar la intención y, si debe forzar, añadir un parámetro de «forzar» a `DownloadVoucherXml`.
- 🟡 `[ISO-25010: Adecuación funcional]` Claves nuevas en `FAILED_ONLY` — **Qué:** una clave listada que ese modo no consulta y que nunca se había registrado queda fuera del resumen. **Por qué:** así se cumple el cuadre de totales, pero el SRS no dice cómo contarlas. **Sugerencia:** confirmarlo; ya consta en `progress.md`.

### Arquitectura y diseño

✅ Limpio: la composición concreta está en `real_runner_factory.py` y el resto depende de puertos; las reglas de selección son una tabla; `RunnerKind` es un enum de dominio y las variables nuevas son obligatorias como el resto de la configuración (ADR-010).

- 🟡 `[ISO-25010: Seguridad]` El ejecutor real queda como valor de los tres `.env.<ambiente>` — **Qué:** `SRI_DESCARGAS_RUNNER=real` en dev, qa y prod. **Por qué:** al crear un trabajo se abre Edge en el equipo del servidor; quien quiera probar la API sin el SRI debe poner `simulado` en un `.env` local. **Impacto:** sorpresa operativa, no un defecto. **Sugerencia:** mantenerlo documentado (el manual y `progress.md` ya lo dicen) o dejar `simulado` en qa.
- 🟡 `[ISO-25010: Fiabilidad]` Esperas de reintento no escuchan la cancelación — **Qué:** `RetryPolicy` duerme hasta 32 s sin mirar la señal. **Por qué:** una cancelación espera esa pausa. **Sugerencia:** pasar un `sleep` interrumpible (`Event.wait`) desde la composición real; ya lo había señalado la revisión de US-007.
- 🟡 `[ISO-25010: Mantenibilidad]` Acceso a un atributo privado en una prueba — **Qué:** `test_real_job_runner_shutdown` reemplaza `_download._authorization`. **Sugerencia:** inyectar la consulta bloqueante desde `Harness` (ya hay un parámetro `authorization`).
- 💡 `[ISO-25010: Mantenibilidad]` `FetchedListings` y su fábrica — **Qué:** `ListingsUseCase` duplica la firma de `FetchVoucherListings.execute`. **Sugerencia:** si crece, extraer un puerto de aplicación común.

### Dimensiones no evaluadas

Ninguna.

### Feedback adicional

- Dos desajustes con el contrato detectados y corregidos con sus pruebas: los motivos de `MISSING` ahora son los códigos en inglés de MD-005, y un trabajo `FAILED` durante la descarga conserva el resumen parcial (`JobFailedError.summary`).
- Buenas decisiones: el estado de cada clave se guarda en cuanto termina (la cancelación y la parada no pierden nada), el pase de pasos a la bitácora por `StepRecordingReporter` sin cambiar el puerto `JobRunner`, y una prueba de integración de la API con la cadena real y dobles.
- Un detalle de proceso: los tests de arranque ya no crean la carpeta real de perfiles en `%LOCALAPPDATA%` porque redirigen `SRI_DESCARGAS_PROFILES_DIR` a `tmp_path`.

## Próximas acciones

Sin acciones pendientes bloqueantes. Antes de usarlo con clientes reales: la verificación manual de punta a punta contra el portal y el web service del SRI.

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=7067a70288d061a4d6bff0614b4a9e34293e781b · base=b2ddc81 · generated=2026-11-18 -->
