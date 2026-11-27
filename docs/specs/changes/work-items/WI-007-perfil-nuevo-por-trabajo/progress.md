# Progreso: WI-007 — Perfil de Edge nuevo en cada trabajo

| Unidad | Estado |
|--------|--------|
| WI-007 | Done |

**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```text
~ src/sri_descargas/infrastructure/sri_portal/playwright_portal_session.py
~ src/sri_descargas/infrastructure/config/app_settings.py
~ tests/unit/test_portal_session_logic.py
~ .env.dev
~ .env.qa
~ .env.prod
~ docs/manual-api/README.md
~ docs/architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md
~ docs/adr/ADR-001-estrategia-obtencion-comprobantes-sri.md
```

**Decisiones adicionales:**
- El nombre de `SRI_DESCARGAS_PROFILES_DIR` y `--profiles-dir` se conserva; ahora indican la carpeta donde se crea el perfil de cada trabajo.
- Sustituye la reutilización de sesión de US-005 y la decisión de perfil persistente de ADR-001, que lleva una nota de actualización. US-005 y SRS-001 quedan como historia de lo decidido entonces.
- Si el perfil anterior no se puede borrar, el trabajo falla con `STORAGE_ERROR`.

**Verificación:** pytest, Ruff, mypy y `scripts/arch/verify.py` en verde.
