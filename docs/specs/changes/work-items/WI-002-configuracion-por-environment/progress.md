---
type: progress
work: WI-002
status: Done
kind: maintenance
created: "2026-11-16 12:00"
updated: "2026-11-16 12:00"
---
# Progreso

## WI-002-configuracion-por-environment: Cargar los valores fijos desde variables de entorno (`.env`)

## Unidades

### WI-002: Cargar los valores fijos desde variables de entorno (`.env`)

<!-- unit:id=WI-002 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 12:00
**Finalizado:** 2026-11-16 13:00
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/infrastructure/config/__init__.py
+ src/sri_descargas/infrastructure/config/app_settings.py
- src/sri_descargas/interfaces/api/settings.py
~ src/sri_descargas/interfaces/api/app.py
~ src/sri_descargas/interfaces/api/server.py
~ src/sri_descargas/__main__.py
+ tests/unit/test_app_settings.py
+ tests/unit/test_config_repository_rules.py
+ tests/integration/api/test_configuracion_documentada.py
~ tests/unit/test_main.py
~ tests/integration/api/test_arranque_servidor.py
- tests/unit/test_server_settings.py
~ .env.ejemplo
~ pyproject.toml
~ requirements.txt
~ requirements-dev.txt
~ docs/manual-api/README.md
~ docs/guia-ejecucion.md
~ docs/architecture/api-descargas/apis/API-001-trabajos-descarga.md
~ docs/architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md
```

**Notas:**
- Batería completa en verde: 178 pruebas, cobertura 100 % (ramas incluidas), Ruff, mypy, import-linter y `scripts/arch/verify.py` (14 PASS).
- `python-dotenv` entra como dependencia transitiva de `pydantic-settings` y se congela en los dos requirements.
- La prueba estática de AC-004 solo permite los literales del host y el puerto por defecto en `infrastructure/config/app_settings.py`.

**Decisiones adicionales:**
- Validación transitoria del host (AC-009): solo `127.0.0.1`, `localhost` y `::1`; la reemplaza WI-003 con la lista `allowed_hosts`.
- `create_app` recibe la configuración opcional para que la descripción de OpenAPI muestre el host y el puerto configurados.
- `ensure_port_available` usa IPv6 cuando el host contiene `:` (caso `::1`).
- Los marcadores de las pruebas de este WI llevan el prefijo `WI-002/` (`WI-002/TC-001`) para no confundirlos con los TC de US-001.

**Cobertura de test cases:**
- TC-014 (especificaciones reflejan la regla del host) y TC-015 (batería de calidad completa) son `Manual` por diseño y no se automatizan; TC-015 lo ejecuta `/quality-check`.
- TC-008 y TC-017 se cubren con pruebas unitarias y de `main()` (sin arrancar un proceso real), en lugar de un arranque de integración completo.
