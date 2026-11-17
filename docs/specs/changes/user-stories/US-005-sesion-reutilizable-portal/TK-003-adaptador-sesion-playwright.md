---
id: TK-003
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-003: Adaptador Playwright de la sesión: Edge, sesión guardada y login de un solo intento

## Descripción

Implementar `PortalSession` con Playwright y el Microsoft Edge del sistema: abrir un perfil persistente por identificación, reutilizar la sesión si al abrir «Comprobantes electrónicos recibidos» no aparece el formulario de inicio de sesión, iniciar sesión con un solo intento si hace falta, detectar el rechazo de credenciales y cerrar siempre el navegador.

## Dependencias

- `PortalSession` y `PortalCredentials` (TK-001) — contrato a implementar.
- `portal_selectors` (TK-002) — URLs y selectores.
- `playwright` 1.65 con `channel="msedge"` — automatización del portal.
- `AuditLog` (US-004) — registro de cada paso.

## Referencias

- **Arquitectura:** [ADR-001: Estrategia de obtención](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-005: Bitácora mensual](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md)
- **Laboratorio:** [LAB-002: Portal SRI en Línea](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md)
- **Estándares:** [Estándares de seguridad](../../../../standards/security.md) · [Estándares de observabilidad](../../../../standards/observability.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/infrastructure/sri_portal/
│   └── + playwright_portal_session.py         # perfil persistente, login y cierre
└── tests/unit/
    └── + test_portal_session_logic.py         # decisiones con una página simulada
```

## Plan de implementación

- [x] **IT-01** — Abrir Edge con un perfil persistente por identificación, sin gestor de contraseñas ni autocompletado.
  El perfil no guarda la clave del SRI.
- [x] **IT-02** — Reutilizar la sesión si no aparece el formulario de inicio de sesión al abrir «Comprobantes electrónicos recibidos».
- [x] **IT-03** — Iniciar sesión con identificación y clave en un solo intento; si el portal rechaza, lanzar `SRI_CREDENTIALS_REJECTED` con mensaje en español sin reintentar.
- [x] **IT-04** — Cerrar el navegador y liberar la sesión al terminar, fallar o cancelarse el trabajo.
- [x] **IT-05** — Aislar las decisiones (sesión vigente, rechazo) en funciones puras y probarlas con una página simulada.
  El adaptador con el portal real queda fuera de la cobertura por configuración del proyecto; se verifica a mano con el LAB-002.

## Observaciones

- La prueba contra el portal real es manual y usa las credenciales de desarrollo de `%USERPROFILE%\.app-contable\.env`.
