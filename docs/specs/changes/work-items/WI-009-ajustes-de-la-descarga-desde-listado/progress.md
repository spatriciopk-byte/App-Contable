---
type: progress
work: WI-009-ajustes-de-la-descarga-desde-listado
status: Done
kind: maintenance
created: "2026-11-27 18:20"
updated: "2026-11-27 19:10"
---
# Progreso

## WI-009-ajustes-de-la-descarga-desde-listado: Ajustes de la descarga desde un listado subido

## Unidades

### WI-009: Ajustes de la descarga desde un listado subido

<!-- unit:id=WI-009 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-27 18:20
**Finalizado:** 2026-11-27 19:10
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
~ src/sri_descargas/application/ports/job_runner.py
~ src/sri_descargas/application/use_cases/download_from_listing.py
~ src/sri_descargas/application/use_cases/download_voucher_xml.py
~ src/sri_descargas/infrastructure/real_job_runner.py
~ src/sri_descargas/infrastructure/real_runner_factory.py
~ src/sri_descargas/infrastructure/sri_portal/captcha_waiter.py
~ src/sri_descargas/infrastructure/sri_portal/playwright_listing_fetcher.py
~ src/sri_descargas/infrastructure/sri_portal/playwright_portal_session.py
~ src/sri_descargas/infrastructure/sri_portal/portal_login.py
~ src/sri_descargas/infrastructure/sri_portal/reconnecting_listing_fetcher.py
~ src/sri_descargas/interfaces/api/listing_size_limit.py
~ src/sri_descargas/interfaces/api/routers/downloads.py
~ tests/unit/real_runner_support.py
~ tests/unit/test_download_from_listing.py
~ tests/unit/test_real_job_runner.py
~ tests/unit/test_real_job_runner_shutdown.py
~ tests/integration/api/test_from_listing.py
~ tests/integration/api/test_descarga_desde_listado.py
~ docs/manual-api/README.md
~ docs/architecture/api-descargas/apis/API-003-descarga-desde-listado.md
~ docs/architecture/api-descargas/README.md
```

**Decisiones adicionales:**
- Un `413` por `Content-Length` ahora se responde antes que un `401`, porque la comprobación del token ocurre después de leer el cuerpo en FastAPI; la prueba anterior «sin token responde 401» pasó a «sin token responde 413».
- `MemoryStore` de las pruebas ahora recuerda lo guardado; las pruebas que reanudan comparten el almacén con el trabajo anterior, igual que el disco.
- En `ALL`, una clave con XML válido en disco se reutiliza sin consultar al SRI (comportamiento ya existente); solo se descarga la que no lo tiene.
- Queda abierta la observación de los campos de formulario con nombre vacío.
