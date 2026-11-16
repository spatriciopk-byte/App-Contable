---
id: TK-001
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-001: Agregar fastapi y uvicorn como dependencias del proyecto

## Descripción

Declarar `fastapi` y `uvicorn` como dependencias de producción, congelarlas en los archivos de requisitos y registrarlas como prohibidas para el dominio, de modo que el resto de tareas pueda construir la API. La instalación en el entorno `.venv` y la modificación de los tres archivos de dependencias requieren la confirmación explícita del usuario antes de ejecutarse.

## Dependencias

- `pyproject.toml` — rangos de dependencias de producción y desarrollo.
- `requirements.txt` y `requirements-dev.txt` — versiones congeladas con `==`.
- `httpx` (ya declarado) — lo usa `TestClient` de FastAPI en las pruebas.
- `import-linter` — contrato `dominio-aislado` con su lista `forbidden_modules`.

## Referencias

- **Arquitectura:** [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md)
- **Documentación técnica:** Ninguna adicional.
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de dependencias y entorno](../../../../standards/devops.md)

## Archivos afectados

```text
App-Contable/
├── ~ pyproject.toml            # rangos de fastapi y uvicorn; forbidden_modules del dominio
├── ~ requirements.txt          # versiones congeladas de producción
└── ~ requirements-dev.txt      # versiones congeladas de desarrollo
```

## Plan de implementación

- [x] **IT-01** — Pedir al usuario confirmación explícita para instalar y modificar los archivos de dependencias.
  Mostrar las versiones que resolverá pip antes de aplicar nada.
- [x] **IT-02** — Declarar `fastapi` y `uvicorn` en `[project].dependencies` de `pyproject.toml` con rangos compatibles.
- [x] **IT-03** — Instalar en `.venv` y congelar las versiones exactas en `requirements.txt` y `requirements-dev.txt`.
  Las dependencias transitivas nuevas también se congelan, sin tocar las existentes.
- [x] **IT-04** — Agregar `fastapi`, `uvicorn` y `starlette` a `forbidden_modules` del contrato `dominio-aislado`.
  Estándar de arquitectura, requisito `dominio-aislado`.
- [x] **IT-05** — Verificar con `verify.py devops`, `lint-imports`, Ruff y mypy.
