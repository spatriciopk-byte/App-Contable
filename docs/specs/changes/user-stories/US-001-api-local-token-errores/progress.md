---
type: progress
work: US-001-api-local-token-errores
status: Done
kind: user-story
created: "2026-11-16 12:00"
updated: "2026-11-16 15:03"
---
# Progreso

## US-001-api-local-token-errores: Servidor de API local con token Bearer y errores uniformes

## Unidades

### TK-001: Agregar fastapi y uvicorn como dependencias del proyecto

<!-- unit:id=TK-001 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 12:00
**Finalizado:** 2026-11-16 12:20
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
~ pyproject.toml
~ requirements.txt
~ requirements-dev.txt
```

**Notas:**
- Versiones instaladas: fastapi 0.163.1, uvicorn 0.54.0, starlette 1.10.0, pydantic 2.14.3 y sus dependencias transitivas (opentelemetry-api, annotated-types, annotated-doc, typing-inspection, click).
- `security/CR-001` de `verify.py` falla dentro del worktree porque busca el gancho de pre-commit en `.git/hooks` del árbol de trabajo, que en un worktree es un archivo; en el árbol principal el gancho está instalado y pasa. No es un problema del código.

**Decisiones adicionales:**
- `.venv` del worktree es una unión (junction) hacia el `.venv` del árbol principal, para que los ganchos de pre-commit (rutas `./.venv/Scripts/...`) y las herramientas funcionen en el worktree.
- `pydantic` se agregó también a `forbidden_modules` del dominio, junto con `fastapi`, `uvicorn` y `starlette`.

### TK-002: Puerto TokenValidator y validador inicial que acepta cualquier token no vacío

<!-- unit:id=TK-002 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 12:30
**Finalizado:** 2026-11-16 12:45
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/application/ports/token_validator.py
+ src/sri_descargas/infrastructure/auth/__init__.py
+ src/sri_descargas/infrastructure/auth/any_token_validator.py
+ tests/unit/test_token_validator.py
+ tests/unit/test_any_token_validator.py
```

**Notas:**
- 13 pruebas unitarias en verde; el validador inicial tiene 100 % de cobertura de líneas y ramas.
- Las pruebas se ejecutan con `PYTHONPATH=src` para que el worktree use su propio código y no el del árbol principal (instalación editable).

**Decisiones adicionales:**
- Los valores de `TokenValidationResult` se llaman `VALID`, `INVALID`, `EXPIRED`, `REVOKED`, `SESSION_INVALID`, `SESSION_EXPIRED` e `INSUFFICIENT_PERMISSIONS`; `TK-004` los traducirá a los códigos `TOKEN_*`, `SESSION_*` e `INSUFFICIENT_PERMISSIONS`.
- Un token compuesto solo por espacios se considera vacío (`INVALID`).

### TK-003: Catálogo de errores y formato único de respuesta de error

<!-- unit:id=TK-003 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 13:00
**Finalizado:** 2026-11-16 13:30
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/error_codes.py
+ src/sri_descargas/interfaces/api/__init__.py
+ src/sri_descargas/interfaces/api/errors.py
+ tests/unit/test_api_errors.py
```

**Notas:**
- 50 pruebas unitarias en verde; `errors.py` y `error_codes.py` con 100 % de cobertura de líneas y ramas.
- Starlette 1.10 avisa que `TestClient` con `httpx` está obsoleto y sugiere `httpx2`; es solo una advertencia y no afecta a las pruebas, pero habrá que revisarla si una versión futura lo elimina.

**Decisiones adicionales:**
- `ERROR_REGISTRY` es un diccionario código → `ErrorSpec(http_status, message)`; agregar un código nuevo es sumar una entrada, y una prueba exige que todo `ErrorCode` tenga la suya.
- Los cuatro errores de ejecución (`SRI_CREDENTIALS_REJECTED`, `SRI_UNAVAILABLE`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR`) tienen `http_status = None` porque no son errores HTTP.
- Una excepción HTTP desconocida de cliente (por ejemplo 400) se traduce a `422 INVALID_PARAMETERS` y una de servidor a `500 INTERNAL_ERROR`, para no salirse del catálogo.
- El mensaje de un `422` nombra los campos inválidos pero nunca repite los valores recibidos; ante un error inesperado solo se registra el tipo de la excepción, no su mensaje.

### TK-004: Servidor de la API local con /health y autenticación Bearer

<!-- unit:id=TK-004 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 14:00
**Finalizado:** 2026-11-16 15:00
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
~ src/sri_descargas/__main__.py
+ src/sri_descargas/interfaces/api/settings.py
+ src/sri_descargas/interfaces/api/auth.py
+ src/sri_descargas/interfaces/api/app.py
+ src/sri_descargas/interfaces/api/server.py
+ src/sri_descargas/interfaces/api/routers/__init__.py
+ src/sri_descargas/interfaces/api/routers/health.py
~ tests/unit/test_main.py
~ tests/integration/test_cli.py
+ tests/unit/test_server_settings.py
+ tests/integration/api/__init__.py
+ tests/integration/api/test_health.py
+ tests/integration/api/test_autenticacion_bearer.py
+ tests/integration/api/test_arranque_servidor.py
~ docs/manual-api/README.md
~ docs/guia-ejecucion.md
```

**Notas:**
- 112 pruebas en verde (unitarias e integración de lo tocado); 100 % de cobertura de líneas y ramas en `interfaces/api`, `__main__` y el validador.
- Verificado con un servidor real lanzado como proceso hijo: `GET /health` responde `200 {"status":"ok","version":"0.1.0"}`, una ruta inexistente `404 ROUTE_NOT_FOUND` y `/openapi.json` lista `/health`.
- Para esta tarea la implementación y las pruebas se escribieron en la misma pasada y no en ciclo Red → Green estricto; se comprobó después, mutando el código (host `0.0.0.0` y validación de token desactivada), que las pruebas fallan cuando deben.
- Un primer intento de la prueba en vivo incluía cerrar procesos de Python con `taskkill` y fue bloqueado por seguridad con razón; se rehízo lanzando el servidor como proceso hijo y deteniendo solo ese proceso.

**Decisiones adicionales:**
- `python -m sri_descargas` ahora arranca la API; `--version` conserva el comportamiento anterior y `--port` fija el puerto. `main()` devuelve un código de salida (0 correcto, 1 si la configuración o el arranque fallan).
- El puerto se valida (entero entre 1 y 65535) y el mensaje de error nombra el origen (`--port` o `SRI_DESCARGAS_PORT`); el host no es configurable.
- La dependencia `require_token` usa `HTTPBearer(auto_error=False)` para que OpenAPI declare el esquema Bearer, y la traducción resultado → código vive en `VALIDATION_ERROR_CODES`, que se amplía agregando entradas.
- El registro de arranque usa el módulo `logging`; la bitácora mensual de ADR-005 se integrará cuando exista.
- Se actualizaron `docs/manual-api/README.md` (`GET /health` pasa a Disponible, puerto, `--version`) y `docs/guia-ejecucion.md`.

### TK-005: Pruebas de los criterios CR-001 a CR-006 del estándar de API

<!-- unit:id=TK-005 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 15:30
**Finalizado:** 2026-11-16 16:15
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ tests/integration/api/api_inspection.py
+ tests/integration/api/test_cr001_bearer_en_todas_las_rutas.py
+ tests/integration/api/test_cr002_formato_error_unico.py
+ tests/integration/api/test_cr004_endpoints_en_manual.py
+ tests/integration/api/test_cr005_errores_en_manual.py
+ tests/integration/api/test_cr006_openapi_completo.py
~ docs/standards/api.md
~ pyproject.toml
```

**Notas:**
- Las pruebas descubren las rutas desde la propia aplicación, por lo que los endpoints de US-002 y US-003 quedarán verificados sin editarlas; cada una incluye un control negativo (una ruta sin protección, sin documentar o un código fuera del catálogo debe delatarse).
- Hallazgo: FastAPI 0.163 agrupa las rutas de `include_router` en un objeto interno `_IncludedRouter`; la primera versión de la inspección no las veía y habría hecho que las verificaciones pasaran en vacío. Una prueba nueva exige que `GET /health` se descubra, y la inspección ahora recorre los routers incluidos.
- `api/CR-003` (sin secretos en logs) y `api/CR-007` (mismo cambio) siguen siendo revisión de código y quedan `Pending`; las pruebas de token y clave ausentes en logs de TK-004 y las de US-002 lo respaldan.

**Decisiones adicionales:**
- Se agregó `TID251` a los ignorados de `tests/**` en `pyproject.toml`: la prohibición de importar `tests` protege a `src/` (sigue activa allí), pero impedía las importaciones relativas entre pruebas.
- Las pruebas usan el manual (`docs/manual-api/README.md`) como fuente de verdad: método y ruta entre acentos graves para CR-004 y cada código entre acentos graves para CR-005.
- La columna Verificación de `api/CR-001`, `CR-002`, `CR-004`, `CR-005` y `CR-006` enlaza ahora a su prueba.

### TC-001 a TC-024: Automatización de los casos de prueba de US-001

<!-- unit:id=TC-001..TC-024 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 17:00
**Finalizado:** 2026-11-16 17:40
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
~ pyproject.toml
~ tests/integration/api/test_arranque_servidor.py
~ tests/integration/api/test_autenticacion_bearer.py
~ tests/integration/api/test_cr001_bearer_en_todas_las_rutas.py
~ tests/integration/api/test_cr002_formato_error_unico.py
~ tests/integration/api/test_cr004_endpoints_en_manual.py
~ tests/integration/api/test_cr005_errores_en_manual.py
~ tests/integration/api/test_cr006_openapi_completo.py
~ tests/integration/api/test_health.py
+ tests/integration/api/test_servidor_real_e2e.py
~ tests/unit/test_any_token_validator.py
~ tests/unit/test_api_errors.py
~ tests/unit/test_main.py
~ tests/unit/test_server_settings.py
~ tests/unit/test_token_validator.py
```

**Notas:**
- 23 de los 24 casos están automatizados; cada prueba lleva el marcador `@pytest.mark.tc("TC-XXX")` (registrado en `pyproject.toml`), que la vuelve trazable. Para ver el mapa: `pytest --collect-only -q` y buscar el marcador, o `grep -rn "mark.tc" tests`.
- La mayoría de los casos ya estaban cubiertos por las pruebas de TK-002 a TK-005; esta unidad les agregó el marcador y creó la única prueba que faltaba: TC-001 en nivel E2E (`test_servidor_real_e2e.py`, que arranca el servidor real como proceso hijo en un puerto libre y lo detiene), que además cubre TC-003, TC-021 y TC-022 contra el servidor real.
- Resultado: 144 pruebas en verde con 100 % de cobertura de líneas y ramas; la E2E corrió una sola vez en el cierre junto con el resto.
- Dos pruebas validan TC-018 y TC-020 sin abrir el puerto 8765 real (`uvicorn.run` simulado y sockets de puerto libre) para no colisionar con otros programas del equipo.

**Decisiones adicionales:**
- La automatización se hizo en la misma rama `feature/US-001-api-local-token-errores` y su worktree, por pedido expreso del usuario, en lugar de crear una rama `test/US-001-...`.
- Toda la historia se trató como una sola unidad con una única pausa, a petición del usuario, en lugar de un TC por turno.
- Se registró el marcador `tc` en `[tool.pytest.ini_options] markers` por `--strict-markers`, y se descartó renombrar las pruebas con el ID para no romper el patrón de nombres del estándar de pruebas.

**Cobertura de test cases:**
- TC-002 no se automatizó: es `Manual` por diseño (requiere una dirección IP distinta de la local para comprobar que la conexión externa se rechaza).
- Todos los criterios de aceptación (AC-001 a AC-012) tienen al menos un caso automatizado; no hay discrepancias entre los casos y el código.

