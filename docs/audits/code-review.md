# Code Review — US-007-descarga-xml-por-clave

**Veredicto:** ✅ Aprobado — sin hallazgos bloqueantes; observaciones menores y un caso real ya corregido durante la revisión.
**Fecha:** 2026-11-18 13:20
**Rama:** feature/US-007-descarga-xml-por-clave
**Commit:** 676b755
**Modo:** default
**Diff:** main @686c399 — 31 archivos, +2320/−23 líneas (incluye pruebas, respuestas grabadas sintéticas y especificaciones)

## Resumen

Se revisó el diff de la rama contra `main`: puerto y cliente SOAP, clasificación de la respuesta, reintentos con límite de simultáneas, almacén de XML por mes y el caso de uso `DownloadVoucherXml`. El diseño respeta las capas y la intención de la US-007. Durante la revisión se detectó y corrigió un fallo real (ver «Feedback adicional»); quedan solo observaciones menores.

## Intención detectada

[US-007](../specs/changes/user-stories/US-007-descarga-xml-por-clave/README.md): obtener del web service público del SRI el XML autorizado de cada clave, clasificarlo (`DESCARGADO`, `NO_AUTORIZADO`, `FALTANTE`), guardarlo en la carpeta del mes de emisión, reutilizar XML ya existentes válidos, reintentar con espera creciente y limitar las conexiones a la lista blanca, sin ramas por tipo de comprobante (ADR-004, ADR-007, ADR-011).

## Hallazgos

Leyenda de severidad: `🔴` Crítico · `🟠` Mayor · `🟡` Menor · `💡` Sugerencia · `✅` Limpio.

### Análisis semántico (intención)

✅ Limpio: los AC-001 a AC-008 y BR-02/BR-04 se implementan. El mensaje 80 solo cuenta con estado `RECHAZADA`, el XML existente se valida (estado, comprobante bien formado y misma clave) antes de reutilizarlo y los reintentos distinguen fallos transitorios de definitivos.

- 🟡 `[ISO-25010: Adecuación funcional]` «6 intentos» vs «6 reintentos» — **Qué:** el plan de TK-003 dice «máximo 6 intentos» y AC-006 «reintentar como máximo 6 veces con esperas de 1 a 32 s». Se implementaron 6 reintentos (7 intentos), que son las seis esperas. **Por qué:** es una interpretación entre dos textos. **Impacto:** una clave puede consultarse una vez más de lo que alguien leyera en la TK. **Sugerencia:** confirmar la lectura y, si hace falta, cambiar `DEFAULT_MAX_RETRIES`. Ya consta en `progress.md`.

### Arquitectura y diseño

✅ Limpio: aplicación solo conoce puertos (`CountedAuthorizationService`, `VoucherXmlStore`, `KeyStateRepository`); las reglas de clasificación son una tabla; el cliente SOAP usa el cliente HTTP protegido, no sigue redirecciones y lee las respuestas con un parser que no resuelve entidades externas; la escritura del XML es atómica y no deja temporales.

- 🟡 `[ISO-25010: Fiabilidad]` Claves repetidas en `execute_all` — **Qué:** si el llamador pasa la misma clave dos veces se consulta dos veces y dos hilos escriben el mismo archivo. **Por qué:** BR-02 pide no descargarla dos veces; hoy lo garantizan los listados (TK-003 de US-006), no este caso de uso. **Impacto:** una consulta de más (el reemplazo atómico evita archivos corruptos). **Sugerencia:** deduplicar `access_keys` al inicio de `execute_all`.
- 🟡 `[ISO-25010: Fiabilidad]` Las esperas de reintento no escuchan la cancelación — **Qué:** `RetryPolicy` duerme hasta 32 s sin mirar la señal de cancelación. **Por qué:** una cancelación espera a que termine la pausa. **Sugerencia:** pasar un `sleep` interrumpible (`Event.wait`) desde el ejecutor real (US-008).
- 💡 `[ISO-25010: Mantenibilidad]` URL del servicio en el código — **Qué:** `DEFAULT_SERVICE_URL` suma un segundo aviso de `security/CR-006`. **Sugerencia:** decidirlo junto con las URLs del portal (mover ambas a la configuración por entorno).

### Dimensiones no evaluadas

Ninguna.

### Feedback adicional

- **Fallo real corregido durante la revisión:** un comprobante con su propia sección CDATA habría hecho fallar el guardado con un `ValueError` sin tratar (`]]>` dentro del CDATA exterior). Se corrigió con un respaldo a texto escapado y una prueba que guarda y relee ese caso (`fix(storage)`).
- Buenas decisiones: errores transitorios y definitivos separados por tipo, `STORAGE_ERROR` sin ruta ni identificación en el mensaje, fixtures sintéticos sin datos reales y una prueba de integración con la cadena real (cliente, reintentos, clasificación y disco).

## Próximas acciones

Sin acciones pendientes bloqueantes. Opcionales: las tres observaciones 🟡 y la 💡, a cerrar con el ejecutor real (US-008).

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=35b8ea512b8a9a2076d755d1ec6d4308370818fd · base=686c399 · generated=2026-11-18 -->
