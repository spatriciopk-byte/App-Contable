# Revisión de código — US-002-crear-consultar-trabajos-descarga

**Veredicto:** ✅ Aprobado
**Fecha:** 2026-11-16 19:15
**Rama:** feature/US-002-crear-consultar-trabajos-descarga (base: main @ e4d1aa7)
**Commit:** 310518c + cambios sin commitear
**Modo:** default
**Intención:** [US-002](../specs/changes/user-stories/US-002-crear-consultar-trabajos-descarga/README.md) — crear y consultar trabajos de descarga con su ciclo de vida, validación de la solicitud, carpetas configurables y un ejecutor intercambiable.

## Resumen

El cambio entrega el ciclo de vida completo del trabajo siguiendo la arquitectura hexagonal: el dominio (`DownloadJob`, validación, estimador) no depende de nada externo, los casos de uso hablan con puertos (`JobRunner`, `JobRepository`, `JobScheduler`, `Clock`) y los endpoints solo traducen. Durante la revisión se corrigió un hallazgo (estado final visible antes que el resumen entre hilos). Sin hallazgos bloqueantes pendientes.

## Dimensiones

| Dimensión | Estado |
| --------- | ------ |
| Intención | ✅ Evaluada: AC-001 a AC-017 implementados |
| Arquitectura y diseño | ✅ Evaluada: capas respetadas, enums y puertos en su sitio, tablas en lugar de cadenas de `if` |
| Feedback | ✅ Evaluada |

## Hallazgos

### 🟠 Mayor — Fiabilidad (corregido): estado final visible antes que su resumen

[download_job.py](../../src/sri_descargas/domain/download_job.py) asignaba el estado final antes de fijar el resumen, el resultado y descartar la clave; una consulta `GET` desde otro hilo podía ver un trabajo `COMPLETED` con `outcome` y `summary` en `null`. **Corrección aplicada:** el estado final se asigna al último en `_finish`, con una prueba que lo verifica con un doble que observa el orden de asignaciones.

### 🟡 Menor — Fiabilidad: si el programador falla, el trabajo queda en cola

Si `schedule` lanzara una excepción (por ejemplo, no poder crear el hilo), el trabajo quedaría registrado en `QUEUED` y ocuparía el turno hasta reiniciar el servidor. Es un caso muy poco probable; si preocupa, `CreateDownloadJob` podría marcarlo `FAILED` con `INTERNAL_ERROR` ante ese error. No bloquea.

### 🟡 Menor — Mantenibilidad: los hilos terminados se acumulan

`BackgroundJobExecutor` conserva la lista de hilos para poder esperarlos; como solo hay un trabajo activo y el estado vive en memoria, crece muy despacio. Se puede limpiar al programar un trabajo nuevo cuando la descarga real exija uso prolongado.

### 💡 Sugerencia — Seguridad

La clave del SRI solo vive en el objeto del trabajo mientras está activo y se descarta al terminar; el log del ejecutor registra únicamente el tipo del error inesperado, no su texto. Las pruebas de punta a punta verifican que no aparece en respuestas, logs ni archivos.

## Aspectos positivos

- Validación de identificación por tabla según el tercer dígito (extensible) y razones de rechazo sin valores recibidos.
- Los valores por defecto de las carpetas viven en `.env.<ambiente>` y el arranque no abre el puerto si no puede escribir.
- Pruebas con trazabilidad a los casos `TC-XXX` y cobertura del 100 % en lo nuevo.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=ce36670420364834998cde961eecd06f9b29fbf6 · base=e4d1aa7 · generated=2026-11-16 -->
