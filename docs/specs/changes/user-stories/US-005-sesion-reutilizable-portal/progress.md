---
type: progress
work: US-005
status: In Progress
kind: user-story
created: "2026-11-17 14:20"
updated: "2026-11-17 14:20"
---
# Progreso

## US-005-sesion-reutilizable-portal: Sesión reutilizable del portal SRI en Línea

## Unidades

### TK-001: Puerto PortalSession y credenciales efímeras

<!-- unit:id=TK-001 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 14:20
**Finalizado:** 2026-11-17 14:35
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/domain/portal_credentials.py
+ src/sri_descargas/application/ports/portal_session.py
+ tests/unit/test_portal_credentials.py
+ tests/unit/test_portal_session_port.py
```

**Notas:**
- La US no tiene test cases (`test-cases/`); las pruebas se derivan de los AC-XXX.

**Decisiones adicionales:**
- `PortalSession` es un protocolo genérico en el tipo de página (`PortalSession[PageT]`, sintaxis PEP 695): `open(credentials, reporter)` devuelve un `AbstractContextManager[PageT]`, así la capa de aplicación no conoce Playwright y el adaptador fija su página.
- `PortalCredentials` vive en `domain/` y bloquea `pickle`/`copy` con `TypeError` además de excluir la clave de `repr` y `str`; la identificación se muestra parcialmente oculta.

### TK-002: URLs y selectores del portal en un único módulo

<!-- unit:id=TK-002 · status=Pending -->
**Estado:** Pending

### TK-003: Adaptador Playwright de la sesión: Edge, sesión guardada y login de un solo intento

<!-- unit:id=TK-003 · status=Pending -->
**Estado:** Pending

### TK-004: Captcha: espera de 5 minutos, CAPTCHA_TIMEOUT y captura de error

<!-- unit:id=TK-004 · status=Pending -->
**Estado:** Pending
