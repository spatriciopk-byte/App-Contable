---
type: progress
work: US-006
status: Done
kind: user-story
created: "2026-11-17 17:00"
updated: "2026-11-17 19:55"
---
# Progreso

## US-006-listado-claves-por-tipo: Listado de claves de acceso recibidas por tipo de comprobante

## Unidades

### TK-001: Registro de tipos del portal y puerto ListingFetcher

<!-- unit:id=TK-001 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 17:00
**Finalizado:** 2026-11-17 17:20
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/voucher_type_errors.py
+ src/sri_descargas/application/ports/listing_fetcher.py
+ src/sri_descargas/infrastructure/sri_portal/portal_voucher_types.py
+ tests/unit/test_portal_voucher_types.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.

**Decisiones adicionales:**
- `ListingFetcher` expone `ensure_enabled(voucher_type)` además de `fetch(...)`: el caso de uso valida todos los tipos pedidos antes de abrir el portal (AC-006) sin conocer el registro, que vive en infraestructura.
- `fetch` devuelve los bytes del listado tal como llegó (vacío si no hay comprobantes) y acepta `day=None` para todo el mes.
- El registro rechaza habilitar un tipo que el portal no ofrece (la guía de remisión `06`) con `ValueError`; pedirlo en una descarga produce `VoucherTypeNotEnabledError`.

### TK-002: Validación de la clave de acceso y mes de emisión

<!-- unit:id=TK-002 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 17:30
**Finalizado:** 2026-11-17 17:50
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/access_key.py
+ tests/unit/test_access_key.py
+ tests/unit/access_key_support.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.
- `domain/access_key.py` no existía: lo crea esta tarea. US-007 TK-004 debe reutilizar `issue_month` y no volver a escribirlo.

**Decisiones adicionales:**
- Además de lo pedido, el módulo expone `issue_date` (fecha completa), de la que `issue_month` deriva el mes `AAAA-MM`; ambos lanzan `ValueError` ante una clave mal formada o una fecha inexistente.
- La prueba usa un vector calculado aparte (`_VALID_KEY`) y un generador de claves ficticias en `tests/unit/access_key_support.py`, que reutilizarán las pruebas de TK-003 y TK-004; no hay claves ni RUC reales.

### TK-003: Lectura del listado .txt del portal

<!-- unit:id=TK-003 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 18:00
**Finalizado:** 2026-11-17 18:30
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/voucher_listing.py
~ src/sri_descargas/domain/access_key.py
+ tests/unit/test_voucher_listing.py
+ tests/unit/listing_support.py
+ tests/integration/fixtures/listados/facturas_ficticias_2026-10.txt
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.

**Decisiones adicionales:**
- El tipo de cada clave se toma de los dígitos 9 y 10 de la propia clave (`voucher_type_code`, añadido a `access_key.py`), no del texto de la columna `TIPO_COMPROBANTE`, que es una etiqueta del portal sin mapeo definido.
- El encabezado exige las 12 columnas esperadas pero tolera columnas adicionales; si falta alguna lanza `ListingFormatError` (el formato del portal cambió). Un archivo vacío o con solo el encabezado es 0 comprobantes, no un error.
- Las filas sin clave se descartan y no cuentan en `row_count`; una clave repetida se cuenta en `duplicates`, sea válida o inválida.
- El fixture `facturas_ficticias_2026-10.txt` es sintético (emisor 9999999999001, receptor 0999999999, claves generadas por `access_key_support`); no se copió nada de `salida/` de LAB-002, que tiene datos reales. La deduplicación entre listados de distintos meses la hará el caso de uso (TK-004).

### TK-004: Caso de uso FetchVoucherListings: recorrido del período y listado original

<!-- unit:id=TK-004 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 18:40
**Finalizado:** 2026-11-17 19:15
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/application/use_cases/fetch_voucher_listings.py
+ src/sri_descargas/application/ports/listing_store.py
+ src/sri_descargas/infrastructure/filesystem/listing_file_store.py
+ tests/unit/test_fetch_voucher_listings.py
+ tests/unit/test_listing_file_store.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.

**Decisiones adicionales:**
- Hexagonal: la aplicación no importa `OutputLayout`; se añadió el puerto `ListingStore` (`application/ports/listing_store.py`) y su adaptador `ListingFileStore` en `infrastructure/filesystem`, que usa `OutputLayout` y guarda `listados/listado_<tipo>_<AAAA-MM>.txt`. No estaban en el plan de la TK.
- «Mes a mes y día a día»: se interpreta como un listado del **mes completo** por tipo (`day=None`), porque BR-04 trabaja por mes de emisión y LAB-002 confirmó que «Todos» devuelve el mes. «Sin pasar del día actual» se aplica no pidiendo meses futuros y omitiendo el mes en curso cuando hoy es día 1 (el portal rechaza pedirlo, LAB-002). Si el portal exigiera pedir día por día, se cambia en TK-005 sin tocar este caso de uso.
- Un listado vacío (0 bytes) no se guarda y se registra con `row_count = 0`; uno con solo encabezado sí se guarda y también cuenta 0.
- Las claves emitidas fuera del rango pedido se conservan y se listan en `out_of_range`; la deduplicación (BR-02) abarca todos los listados del período y tipos.
- Acepta una señal de cancelación opcional: al activarse devuelve lo obtenido hasta ahí.

### TK-005: Adaptador Playwright del listado de comprobantes recibidos

<!-- unit:id=TK-005 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 19:25
**Finalizado:** 2026-11-17 19:55
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/infrastructure/sri_portal/playwright_listing_fetcher.py
+ tests/unit/test_listing_fetcher_logic.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX y las BR-XX.
- **Sin verificar con el portal real** (manual, con las credenciales de desarrollo): el valor `0` del selector de día para «Todos», el orden de las selecciones, qué ocurre tras resolver el captcha (si hay que volver a pulsar «Consultar») y cómo se ve un mes sin comprobantes. `PlaywrightListingPage` y las constantes de tiempo están fuera de la cobertura por configuración.
- `PlaywrightListingFetcher` es **por trabajo**: recibe la página que abre `PortalSession` y no se cablea todavía a ningún ejecutor ni a `create_app`.

**Decisiones adicionales:**
- Un mes sin comprobantes se detecta porque **no aparece el enlace «Descargar reporte»** y se devuelve `b""`; LAB-002 no documenta el texto del aviso del portal, así que no se interpretan mensajes. Si el portal falla de otra forma, el resultado sería un falso «0 comprobantes»: confirmarlo a mano.
- Las decisiones se prueban contra el protocolo `ListingPage`; `PlaywrightListingPage` es la capa delgada que adapta la `Page` real (selección con espera de AJAX y descarga con `expect_download`).
- El portal que no muestra el formulario o no entrega el archivo termina el trabajo con `SRI_UNAVAILABLE`, registrando antes un evento `ERROR` (que genera la captura); el captcha vencido sigue siendo `CAPTCHA_TIMEOUT` (TK-004 de US-005).
- El selector del tipo se resuelve con `registry.portal_code_for`, que rechaza un tipo no habilitado sin tocar la página.
