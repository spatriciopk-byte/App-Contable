---
type: progress
work: US-006
status: In Progress
kind: user-story
created: "2026-11-17 17:00"
updated: "2026-11-17 17:00"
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

<!-- unit:id=TK-004 · status=Pending -->
**Estado:** Pending

### TK-005: Adaptador Playwright del listado de comprobantes recibidos

<!-- unit:id=TK-005 · status=Pending -->
**Estado:** Pending
