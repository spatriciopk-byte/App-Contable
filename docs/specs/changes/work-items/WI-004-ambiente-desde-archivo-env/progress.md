---
type: progress
work: WI-004
status: Done
kind: maintenance
created: "2026-11-16 18:27"
updated: "2026-11-16 18:27"
---
# Progreso

## WI-004-ambiente-desde-archivo-env: Elegir el ambiente desde el archivo `ambiente.env` y sin valor por defecto en el código

## Unidades

### WI-004: Elegir el ambiente desde el archivo `ambiente.env` y sin valor por defecto en el código

<!-- unit:id=WI-004 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 18:27
**Finalizado:** 2026-11-16 18:27
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ ambiente.env
~ .env.dev
~ .env.qa
~ .env.prod
~ src/sri_descargas/infrastructure/config/app_settings.py
~ tests/unit/test_app_settings.py
~ tests/unit/test_config_repository_rules.py
~ docs/guia-ejecucion.md
~ docs/manual-api/README.md
~ docs/architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md
~ docs/standards/devops.md
```

**Notas:**
- Pruebas (306), Ruff, mypy, import-linter y `scripts/arch/verify.py` en verde.
- Sin casos de prueba TC-XXX documentados: las pruebas cubren AC-001 a AC-006 directamente; AC-006 se cubrió tras `coverage-verify` con una prueba estática de la documentación.

## Decisiones adicionales

- Se invirtió una aserción de WI-003/TC-029 (`.env.ejemplo` no debía existir): ahora se comprueba que `ambiente.env` existe, se versiona y no hay plantilla adicional.
- `resolve_environment` ya no recibe un mapeo de variables; usa `pydantic-settings` (entorno y `ambiente.env`), y `load_app_settings(env_files=...)` no exige ambiente.
- A petición del usuario, un único archivo `ambiente.env` versionado (sin plantilla ni copia local).
