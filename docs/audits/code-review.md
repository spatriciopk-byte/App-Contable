# Code Review — US-003-cancelar-reintentar-trabajos

**Veredicto:** ✅ Aprobado — sin hallazgos bloqueantes; la implementación cubre los ocho criterios de aceptación con un diseño coherente con la arquitectura hexagonal.
**Fecha:** 2026-11-17 13:00
**Rama:** feature/US-003-cancelar-reintentar-trabajos
**Commit:** ab5889f
**Modo:** default
**Diff:** main @541ad4f — 3 commits sobre la base

## Resumen

Se revisó el diff completo de la rama contra `main`: cancelación cooperativa, parada del servidor, reintento de claves `FALTANTE` y los endpoints `DELETE` y `POST .../retry`. Las tres dimensiones quedan limpias; hay tres observaciones menores que no bloquean.

## Intención detectada

[US-003](../specs/changes/user-stories/US-003-cancelar-reintentar-trabajos/README.md) y sus TK-001 a TK-003: cancelar un trabajo en curso (AC-001 a AC-003, AC-008) y reintentar solo las claves `FALTANTE` sin sesión en el portal ni clave del SRI (AC-004 a AC-007).

## Hallazgos

Leyenda de severidad: `🔴` Crítico · `🟠` Mayor · `🟡` Menor · `💡` Sugerencia · `✅` Limpio.

### Análisis semántico (intención)

✅ Limpio — cada criterio tiene implementación: `CancelDownloadJob` y el `409`/`404` (AC-001, AC-002), `lifespan` con `shutdown` (AC-003), `RetryMissingKeys` (AC-004, AC-005, AC-007), reintento sin `password` (AC-006) y cancelación por el puerto `JobScheduler` (AC-008).

### Arquitectura y diseño

✅ Limpio — los casos de uso dependen de puertos (`JobScheduler`, `KeyStateRepository`), la infraestructura implementa y el router solo traduce errores; no hay `if/elif` por tipo. Observaciones menores:

- 🟡 `[ISO-25010: Fiabilidad]` Trabajo cancelado tras agotar `stop_timeout` — **Qué:** si el runner no se detiene a tiempo, `CancelDownloadJob` cancela el trabajo directamente y el runner, al seguir informando progreso o fallar, lanza `InvalidJobTransitionError` dentro de su hilo (`run_download_job.py`, `_fail`/`_finish_progress`). **Por qué:** la excepción queda sin capturar en el hilo daemon. **Impacto:** solo en el caso límite de un runner que ignora la señal por más de 30 s. **Sugerencia:** guardar `job.status.is_final` también en `_fail`, como ya hace `_cancel`.
- 🟡 `[ISO-25010: Eficiencia en el desempeño]` `BackgroundJobExecutor._running` nunca elimina hilos terminados — **Por qué:** crece con cada trabajo mientras el servidor vive. **Sugerencia:** retirar la entrada al terminar el hilo cuando se persistan los trabajos.
- 💡 `[ISO-25010: Mantenibilidad]` `POST /v1/downloads` informa `job.status` en vivo, mientras el reintento fija `QUEUED`; unificar criterio en una historia posterior.

### Dimensiones no evaluadas

Ninguna.

### Feedback adicional

Buena cobertura de casos límite (carrera entre cancelar y terminar, cancelación de un trabajo en cola, claves de otros estados nunca consultadas) y pruebas de integración que verifican que la clave del SRI no aparece en las respuestas.

## Próximas acciones

Sin acciones bloqueantes. Opcionales: guardar el estado final en `_fail` y limpiar hilos terminados del ejecutor.

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=75289f7e2792f4c9919b856d622da6cd568a3bb1 · base=541ad4f · generated=2026-11-17 -->
