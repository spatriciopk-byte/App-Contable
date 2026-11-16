---
type: progress
work: US-001-api-local-token-errores
status: In Progress
kind: user-story
created: "2026-11-16 12:00"
updated: "2026-11-16 12:00"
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

<!-- unit:id=TK-002 · status=Pending -->
**Estado:** Pending

### TK-003: Catálogo de errores y formato único de respuesta de error

<!-- unit:id=TK-003 · status=Pending -->
**Estado:** Pending

### TK-004: Servidor de la API local con /health y autenticación Bearer

<!-- unit:id=TK-004 · status=Pending -->
**Estado:** Pending

### TK-005: Pruebas de los criterios CR-001 a CR-006 del estándar de API

<!-- unit:id=TK-005 · status=Pending -->
**Estado:** Pending
