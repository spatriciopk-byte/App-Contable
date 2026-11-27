# Progreso: WI-006 — Menos recargas del portal y Edge sin bandera de automatización

| Unidad | Estado |
|--------|--------|
| WI-006 | Done |

**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```text
~ src/sri_descargas/infrastructure/sri_portal/playwright_listing_fetcher.py
~ src/sri_descargas/infrastructure/sri_portal/playwright_portal_session.py
~ src/sri_descargas/infrastructure/sri_portal/portal_selectors.py
~ tests/unit/test_listing_fetcher_logic.py
~ tests/unit/test_portal_selectors.py
```

**Decisiones adicionales:**
- Además de lo especificado, el listador lee el aviso del portal antes de intentar la descarga. El enlace «Descargar reporte» siempre está visible, y un día sin datos mostraba «No existen datos…» sin archivo, lo que se tomaba como error. Ahora es un listado vacío; cualquier otro aviso falla con el texto literal del SRI.
- El formulario se reutiliza solo si la consulta anterior terminó sin avisos; si dejó uno, se recarga.

**Verificación:** pytest, Ruff, mypy y `scripts/arch/verify.py` en verde. Un recorrido real de los días 2 a 5 de noviembre con el listador corregido devolvió datos en 2 y 4 y «sin datos» (vacío, sin error) en 3 y 5.
