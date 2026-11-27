# Progreso: WI-008 — Reiniciar la sesión y continuar cuando el SRI rechaza el captcha

| Unidad | Estado |
|--------|--------|
| WI-008 | Done |

**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```text
+ src/sri_descargas/infrastructure/sri_portal/reconnecting_listing_fetcher.py
~ src/sri_descargas/domain/job_errors.py
~ src/sri_descargas/infrastructure/sri_portal/playwright_listing_fetcher.py
~ src/sri_descargas/infrastructure/real_job_runner.py
~ src/sri_descargas/infrastructure/real_runner_factory.py
+ tests/unit/test_reconnecting_listing_fetcher.py
~ tests/unit/test_listing_fetcher_logic.py
~ tests/unit/real_runner_support.py
~ docs/manual-api/README.md
~ docs/architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md
```

**Decisiones adicionales:**
- No se puso una pausa fija entre consultas: el usuario decidió no agregarla.
- No se simula comportamiento humano ni se usa ningún servicio de captcha; solo se espera y se reintenta (BR-01).
- Esperas de 20, 40, 80, 160 y 300 s (unos 10 minutos como máximo por captcha rechazado). Al agotarlas, el trabajo termina `FAILED` con el aviso literal del SRI.
- La cancelación durante la espera devuelve un listado vacío para esa consulta y detiene el recorrido.

**Pendiente:** no se probó de punta a punta contra el portal real con este cambio.

**Verificación:** pytest, Ruff, mypy, import-linter y `scripts/arch/verify.py` en verde.
