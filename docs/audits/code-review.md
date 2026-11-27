# Code Review — US-015-descarga-desde-listado-subido

**Veredicto:** ✅ Aprobado — sin hallazgos bloqueantes; cinco observaciones menores o sugerencias.
**Fecha:** 2026-11-27 17:30
**Rama:** feature/US-015-descarga-desde-listado-subido
**Commit:** 48bc9d9
**Modo:** default
**Diff:** main @afd4e6a — 52 archivos, +1869/−263 líneas (16 de `src/`)

## Resumen

Se revisó el diff completo de la rama contra `main` en las tres dimensiones. La historia hace lo que pide: extrae el tramo posterior al listado a un servicio compartido, lo reutiliza el trabajo del portal y el nuevo endpoint, y no abre el portal ni toca credenciales. No hay hallazgos que bloqueen la integración.

## Intención detectada

[US-015](../specs/changes/user-stories/US-015-descarga-desde-listado-subido/README.md): subir el listado `.txt` tal como lo baja el SRI y descargar los XML por el web service sin abrir el portal, con un servicio compartido en el mismo proceso que también usa el trabajo de descarga actual. Fuente: la historia y sus criterios `AC-001` a `AC-009`.

## Hallazgos

Leyenda de severidad: `🔴` Crítico · `🟠` Mayor · `🟡` Menor · `💡` Sugerencia · `✅` Limpio.

### Análisis semántico (intención)

✅ Limpio. Cada criterio de aceptación tiene su implementación: el endpoint multipart con token (`AC-001`), la lectura con `parse_listing` y varios meses y tipos (`AC-002`), los `422` de formato, receptor único y coincidencia de `identification` (`AC-003`, `AC-004`), el `202` con trabajo consultable y cancelable y el `409` (`AC-005`), la conciliación y reanudación por modo (`AC-006`), el servicio compartido usado por ambos caminos (`AC-007`), el `413` sin conservar el archivo (`AC-008`) y la documentación (`AC-009`). Que el trabajo `LISTING` no abre el portal ni pide la clave del SRI queda cubierto por `uses_portal`, no por comparaciones de tipo.

### Arquitectura y diseño

✅ Limpio en lo estructural: la capa de aplicación no importa infraestructura (el servicio recibe `month_directory` como función), el dominio sigue aislado, y los puntos de variación (`uses_portal`, `select_keys`) se extienden por tabla y no por cadenas de `if` por tipo.

- 🟡 `[ISO-25010: Mantenibilidad]` `StepRecorder` definido dos veces — **Qué:** el alias `StepRecorder = Callable[[int, str, AuditStatus, str], object]` existe en [download_from_listing.py](../../src/sri_descargas/application/use_cases/download_from_listing.py) y en [portal_login.py](../../src/sri_descargas/infrastructure/sri_portal/portal_login.py). **Por qué:** dos definiciones idénticas pueden divergir y contradicen la regla de no duplicar (ADR-007). **Impacto:** bajo. **Sugerencia:** que `portal_login.py` importe el alias de la capa de aplicación (infraestructura puede importar de aplicación).
- 🟡 `[ISO-25010: Seguridad]` El límite de tamaño no se aplica a peticiones sin cabecera `Authorization` — **Qué:** [listing_size_limit.py](../../src/sri_descargas/interfaces/api/listing_size_limit.py) solo responde `413` si la petición trae `Authorization`; sin ella, FastAPI lee y copia todo el cuerpo multipart a disco antes de responder `401`. **Por qué:** un cliente local sin token puede hacer escribir un cuerpo de tamaño arbitrario a un archivo temporal. **Impacto:** bajo, porque la API escucha solo en el host de la lista blanca y la lectura se hace una sola vez. **Sugerencia:** aplicar la comprobación por `Content-Length` sin exigir la cabecera (respondiendo `413` antes que `401` a lo sumo en ese caso extremo) o documentar la limitación como aceptada.
- 🟡 `[ISO-25010: Adecuación funcional]` `identification` no se recorta antes de compararse — **Qué:** `CreateDownloadFromListing` compara `identification != recipient` sin quitar espacios, y un valor con espacios ya falla antes en la validación del formato. **Por qué:** [API-003](../architecture/api-descargas/apis/API-003-descarga-desde-listado.md) dice «comparación exacta tras recortar espacios». **Impacto:** bajo, el efecto es un `422 INVALID_PARAMETERS` en vez de aceptar el valor. **Sugerencia:** recortar el campo en el endpoint o corregir la frase del contrato.
- 💡 `[ISO-25010: Eficiencia en el desempeño]` El listado se decodifica y recorre dos veces — **Qué:** `_read_listing` llama a `parse_listing` y luego a `listing_recipients`. **Por qué:** cada llamada vuelve a decodificar y dividir el contenido. **Impacto:** despreciable con el límite de 5 MB. **Sugerencia:** si el límite sube mucho, devolver los receptores desde una sola pasada.

### Dimensiones no evaluadas

Ninguna.

### Feedback adicional

- Bien resuelto: extraer el servicio sin cambiar el comportamiento del trabajo del portal, con las pruebas de `RealJobRunner` intactas, y reutilizar `parse_listing`, `resolve_download_mode` y `_job_in_progress` en lugar de duplicarlos.
- Bien resuelto: la identificación llega a la bitácora siempre enmascarada (`AuditEvent` la enmascara) y los mensajes de error no repiten el contenido del archivo ni el receptor.
- 💡 `test_the_uploaded_listing_is_not_kept_on_disk` en [test_from_listing.py](../../tests/integration/api/test_from_listing.py) tiene una aserción débil (`no existe la carpeta o no hay `.txt``); podría comprobar que la carpeta de salida queda vacía tras subir un listado.

## Próximas acciones

1. Opcional: importar `StepRecorder` desde la capa de aplicación en `portal_login.py`.
2. Opcional: decidir si el límite de tamaño debe aplicarse también sin `Authorization`.
3. Opcional: alinear la frase del recorte de espacios entre el contrato y el código.

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=1eaf1e531c483f01cc7864748a01b13664d101ed · base=afd4e6a · generated=2026-11-27 -->
