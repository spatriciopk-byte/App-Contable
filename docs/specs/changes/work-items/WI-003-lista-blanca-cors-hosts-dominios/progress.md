---
type: progress
work: WI-003
status: Done
kind: maintenance
created: "2026-11-16 16:00"
updated: "2026-11-16 17:30"
---
# Progreso

## WI-003-lista-blanca-cors-hosts-dominios: Lista blanca editable de orígenes CORS, hosts entrantes y dominios salientes

## Unidades

### WI-003: Lista blanca editable de orígenes CORS, hosts entrantes y dominios salientes

<!-- unit:id=WI-003 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 16:00
**Finalizado:** 2026-11-16 17:30
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ config/allowlist.dev.toml
+ config/allowlist.qa.toml
+ config/allowlist.prod.toml
+ .env.dev
+ .env.qa
+ .env.prod
+ .env.laboratorio.ejemplo
- .env.ejemplo
+ src/sri_descargas/domain/allowlist.py
+ src/sri_descargas/domain/outbound_url_guard.py
+ src/sri_descargas/application/ports/allowlist_provider.py
+ src/sri_descargas/infrastructure/config/toml_allowlist_provider.py
+ src/sri_descargas/infrastructure/http/__init__.py
+ src/sri_descargas/infrastructure/http/guarded_http_client.py
+ src/sri_descargas/interfaces/api/allowed_hosts.py
~ src/sri_descargas/domain/enums/error_code_enum.py
~ src/sri_descargas/infrastructure/config/app_settings.py
~ src/sri_descargas/interfaces/api/app.py
~ src/sri_descargas/interfaces/api/errors.py
~ src/sri_descargas/interfaces/api/server.py
~ src/sri_descargas/__main__.py
+ tests/unit/test_allowlist.py
+ tests/unit/test_toml_allowlist_provider.py
+ tests/unit/test_outbound_url_guard.py
+ tests/integration/test_guarded_http_client.py
+ tests/integration/api/test_cr008_host_no_permitido.py
+ tests/integration/api/test_cr009_cors_solo_origenes_listados.py
~ tests/unit/test_app_settings.py
~ tests/unit/test_main.py
~ tests/unit/test_api_errors.py
~ tests/unit/test_config_repository_rules.py
~ tests/integration/api/test_arranque_servidor.py
~ scripts/arch/checks/security.py
~ AGENTS.md
~ scripts/arch/checks/devops.py
~ docs/standards/devops.md
~ docs/guia-ejecucion.md
~ docs/adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md
~ docs/adr/ADR-011-lista-blanca-cors-hosts-dominios.md
~ docs/standards/security.md
~ docs/standards/api.md
~ docs/manual-api/README.md
~ docs/architecture/api-descargas/README.md
~ docs/architecture/api-descargas/models/MD-006-error-api.md
~ docs/specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md
```

**Notas:**
- Batería completa en verde: 293 pruebas, cobertura de ramas 100 %, Ruff, mypy, import-linter y `scripts/arch/verify.py` (18 PASS, incluidos `security/CR-005` y `CR-006` y `devops/CR-003` y `CR-004`).
- La lista blanca se valida en el dominio (`Allowlist`) y se lee con el adaptador TOML; el arranque (`__main__`) la carga, exige que el host de escucha figure en ella y la inyecta en `run_server` y `create_app`.
- `create_app` sin lista blanca (solo pruebas) no restringe el host ni habilita CORS; el arranque siempre la inyecta.
- ADR-010 y ADR-011 pasan a `Accepted`; ADR-010 se enmienda: host, puerto y lista blanca salen del código y viven en `.env.dev`, `.env.qa` y `.env.prod`.
- `AppSettings` ya no tiene valores por defecto; falta una variable ⇒ código 1 nombrando la variable y el archivo.

**Decisiones adicionales:**
- Ampliación pedida por el usuario: archivos `.env.<ambiente>` en la raíz (sin ambiente definido se usa `dev`) y una lista blanca por ambiente; CORS de dev solo con `http://127.0.0.1:3000` y un comentario que indica agregar ahí el origen de cualquier otro dominio o sitio.
- `.env.ejemplo` se reemplazó por `.env.dev`, `.env.qa` y `.env.prod`; la plantilla de credenciales de laboratorio pasó a `.env.laboratorio.ejemplo` (AGENTS.md actualizado).
- Los valores de qa y prod se crearon con host `127.0.0.1`, puerto `8765` y CORS vacío; deben ajustarse al desplegar.
- La ruta de la lista de cada ambiente se define con `SRI_DESCARGAS_ALLOWLIST_FILE` en su `.env.<ambiente>` (sin valor por defecto en el código).
- La coincidencia de hosts ignora el puerto y las mayúsculas y entiende `[::1]:puerto`; la de orígenes es exacta.
- `HOST_NOT_ALLOWED` se agregó al enum de errores, al registro (HTTP 400), al manual, a MD-006 y a la sección 8.1 del SRS-001.
- El middleware de hosts es el más externo, así que rechaza antes de autenticar y antes de aplicar CORS.
- Se reemplazó la validación transitoria de host local de WI-002: se eliminaron sus pruebas `WI-002/TC-016` y `WI-002/TC-017` (el host solo se valida como no vacío en `AppSettings`).

**Cobertura de test cases:**
- TC-020 (batería de calidad completa) es `Manual` por diseño; lo ejecuta `/quality-check`.
- TC-016 y TC-017 de WI-002 quedan obsoletos por AC-011, y TC-005, TC-009 y TC-010 de WI-002 por AC-012 y AC-013: pendiente marcarlos `Obsolete` con `/test-define`.
- Los casos con tipo `Integration` de TC-006, TC-012 y TC-022 se cubren con pruebas unitarias y de `main()` (sin arrancar un proceso real).
