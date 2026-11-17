# Code Review — US-004-bitacora-mensual-bot

**Veredicto:** ✅ Aprobado — sin hallazgos bloqueantes; solo observaciones menores.
**Fecha:** 2026-11-17 13:50
**Rama:** feature/US-004-bitacora-mensual-bot
**Commit:** 4766e85
**Modo:** default
**Diff:** main @487695d — 20 archivos, +1119/−34 líneas (incluye pruebas y especificaciones)

## Resumen

Se revisó el diff de la rama contra `main`: evento `AuditEvent`, puerto `AuditLog`, `MonthlyAuditLog` (escritura mensual, retención y capturas), la conexión con `RunDownloadJob` y `create_app`, y sus pruebas. El diseño respeta las capas hexagonales y la intención de la US-004; solo hay observaciones menores no bloqueantes.

## Intención detectada

[US-004](../specs/changes/user-stories/US-004-bitacora-mensual-bot/README.md): registrar cada ejecución del bot en una bitácora mensual `.log`/`.jsonl` con retención de 12 meses, captura de pantalla solo en eventos `ERROR`, evento de fin siempre (también ante cancelación o parada), RUC parcialmente oculto, sin clave del SRI, y exposición mediante un puerto inyectable (ADR-005, ADR-007).

## Hallazgos

Leyenda de severidad: `🔴` Crítico · `🟠` Mayor · `🟡` Menor · `💡` Sugerencia · `✅` Limpio.

### Análisis semántico (intención)

✅ Limpio: cada criterio de aceptación se implementa. El fin se escribe en un `finally` (`RunDownloadJob.execute`) con `INTERRUMPIDO` si algo aborta, el RUC se oculta en `AuditEvent.__post_init__`, la clave no tiene campo por el que viajar y la captura solo se pide con `AuditStatus.ERROR`.

- 🟡 `[ISO-25010: Fiabilidad]` Parada del servidor con hilo que no responde — **Qué:** `BackgroundJobExecutor.shutdown` espera `stop_timeout` y, si el hilo sigue vivo, no se escribe el evento de fin. **Por qué:** AC-004 pide el fin siempre; en ese caso extremo el log queda sin cierre. **Impacto:** solo con un ejecutor bloqueado más de 30 s; hoy el ejecutor es simulado. **Sugerencia:** cuando exista el bot real, que `shutdown` cierre la ejecución como `INTERRUMPIDO` si el hilo no terminó. Ya consta en las notas de `progress.md`.

### Arquitectura y diseño

✅ Limpio: la dependencia apunta hacia adentro (`AuditEvent` y enums en dominio, puerto en `application/ports`, `MonthlyAuditLog` en infraestructura, cableado en `interfaces`), el reloj y el generador de ids se inyectan y el capturador es un puerto, sin `if` por tipo.

- 🟡 `[ISO-25010: Mantenibilidad]` Estado de ejecuciones que nunca se libera — **Qué:** `MonthlyAuditLog._runs` y `_finished` solo crecen. **Por qué:** en un proceso de larga vida, una entrada por ejecución. **Impacto:** despreciable (unos bytes por ejecución). **Sugerencia:** eliminar la entrada de `_runs` al cerrar la ejecución, conservando una protección ante un segundo `finish_run`.
- 🟡 `[ISO-25010: Mantenibilidad]` El número de paso depende del orden del enum — **Qué:** `_step_label` en `run_download_job.py` usa la posición de `ProgressStep` como `pNN`. **Por qué:** insertar un paso en medio renumera el histórico. **Impacto:** solo trazabilidad histórica. **Sugerencia:** si los pasos reales del portal llegan con su propia numeración (US-005), usarla y retirar esta derivación.
- 💡 `[ISO-25010: Seguridad]` Texto libre en el detalle — **Qué:** `detail` se escribe tal cual. **Por qué:** los adaptadores futuros podrían incluir datos sensibles en mensajes de excepción. **Sugerencia:** mantener la regla de no registrar el detalle de excepciones del portal (como ya hace `RunDownloadJob`) y cubrirla con una prueba cuando existan esos adaptadores.

### Dimensiones no evaluadas

Ninguna.

### Feedback adicional

Buenas decisiones: el `OSError` de la bitácora no tumba el trabajo, el capturador que falla deja el evento `ERROR` registrado con el motivo, y las pruebas cubren los bordes (frontera de año en la retención, detalle multilínea, doble fin).

## Próximas acciones

Sin acciones pendientes bloqueantes. Opcionales: las dos observaciones 🟡 y la 💡 anteriores, para cuando llegue el bot real (US-005).

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=202ece9657067eec962cd09fcf002495070dfe74 · base=487695d · generated=2026-11-17 -->
