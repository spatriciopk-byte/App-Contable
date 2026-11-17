# Code Review — US-006-listado-claves-por-tipo

**Veredicto:** ✅ Aprobado — sin hallazgos bloqueantes; hay un riesgo de fiabilidad con el portal real que conviene verificar a mano.
**Fecha:** 2026-11-17 20:20
**Rama:** feature/US-006-listado-claves-por-tipo
**Commit:** 8e5c6d4
**Modo:** default
**Diff:** main @07062e3 — 24 archivos, +1876/−22 líneas (incluye pruebas, fixture y especificaciones)

## Resumen

Se revisó el diff de la rama contra `main`: puerto `ListingFetcher` y registro de tipos, validación de la clave de acceso, lectura del listado, caso de uso `FetchVoucherListings` con su puerto de almacenamiento y el adaptador Playwright del listado. El diseño respeta las capas hexagonales y la intención de la US-006; las observaciones son menores.

## Intención detectada

[US-006](../specs/changes/user-stories/US-006-listado-claves-por-tipo/README.md): obtener del portal el listado de comprobantes recibidos por mes y tipo, conservarlo tal como llegó, extraer sus claves (inválidas marcadas, válidas una sola vez, en el mes de emisión que indica la clave) y hacerlo con un mecanismo parametrizado por `VoucherType` con registro de tipos y solo la factura habilitada (ADR-007).

## Hallazgos

Leyenda de severidad: `🔴` Crítico · `🟠` Mayor · `🟡` Menor · `💡` Sugerencia · `✅` Limpio.

### Análisis semántico (intención)

✅ Limpio en lo esencial: BR-02, BR-03 y BR-04 y los AC-002 a AC-007 se implementan y se prueban.

- 🟡 `[ISO-25010: Adecuación funcional]` «Día a día» no implementado literalmente — **Qué:** AC-001 dice recorrer «mes a mes y día a día»; `FetchVoucherListings` pide el mes completo (`day=None`) y solo evita meses futuros y el día 1 del mes en curso. **Por qué:** es una interpretación (BR-04 trabaja por mes de emisión y LAB-002 confirmó «Todos»), pero se aparta del texto. **Impacto:** si el portal exigiera el día para el mes en curso, faltarían comprobantes. **Sugerencia:** confirmarlo a mano y, si hace falta, pedir día por día solo en el mes en curso. Ya consta en `progress.md`.
- 🟡 `[ISO-25010: Fiabilidad]` «Sin comprobantes» deducido de que falta el enlace de descarga — **Qué:** `PlaywrightListingFetcher.fetch` devuelve `b""` si «Descargar reporte» no aparece. **Por qué:** un fallo del portal que tampoco muestre el enlace (consulta rechazada, captcha no completado) se registraría como «0 comprobantes» y esa clave nunca se descargaría. **Impacto:** pérdida silenciosa de un mes; LAB-002 no documenta el texto del aviso de un mes vacío. **Sugerencia:** leer el mensaje real del portal para un mes vacío (`MESSAGES_SELECTOR`) y tratar como error cualquier caso sin enlace y sin ese mensaje.

### Arquitectura y diseño

✅ Limpio: la aplicación solo conoce puertos (`ListingFetcher`, `ListingStore`, `Clock`), el registro de tipos reemplaza las ramas por tipo, el adaptador de disco reutiliza `OutputLayout` y `access_key` es un único módulo de dominio que podrá reutilizar US-007.

- 🟡 `[ISO-25010: Mantenibilidad]` Selectores del captcha y valor `0` del día sin verificar — **Qué:** dependen del portal real. **Por qué:** son supuestos de LAB-002 y del estándar de reCAPTCHA. **Sugerencia:** la verificación manual ya está anotada; añadirla a LAB-002 como evidencia cuando se haga.
- 💡 `[ISO-25010: Mantenibilidad]` Dos copias de la constante de 49 dígitos — **Qué:** `_is_ascii_digits` y `len == ACCESS_KEY_LENGTH` se repiten en `voucher_type_code` e `issue_date`. **Sugerencia:** extraer `_require_access_key` y reutilizarlo; es un cambio pequeño.

### Dimensiones no evaluadas

Ninguna.

### Feedback adicional

Buenas decisiones: añadir el puerto `ListingStore` en vez de importar infraestructura en la aplicación, rechazar el tipo no habilitado antes de tocar el portal, un fixture sintético sin datos reales y un vector de módulo 11 calculado aparte.

## Próximas acciones

Sin acciones pendientes bloqueantes. Antes de usarlo con clientes reales: la verificación manual contra el portal (valor `0` del día, comportamiento tras el captcha y mes vacío).

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=7210e7ab74401be9bab5f161da1f9a566054825d · base=07062e3 · generated=2026-11-17 -->
