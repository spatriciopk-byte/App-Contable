---
id: TK-004
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-004: Captcha: espera de 5 minutos, CAPTCHA_TIMEOUT y captura de error

## Descripción

Detectar el captcha del portal, pasar el trabajo a `AWAITING_CAPTCHA` y esperar hasta 5 minutos a que una persona lo resuelva en la ventana de Edge; si no se resuelve, terminar el trabajo con `CAPTCHA_TIMEOUT`, registrando el evento de error con su captura. Incluye el adaptador de captura con Playwright para la bitácora.

## Dependencias

- `PlaywrightPortalSession` (TK-003) — donde aparece el captcha.
- `ProgressReporter.awaiting_captcha` y `captcha_resolved` — cambio de estado del trabajo.
- `ScreenshotCapturer` y `AuditLog` (US-004) — captura en eventos de error.
- `Clock` o espera inyectable — pruebas del límite de 5 minutos.

## Referencias

- **Arquitectura:** [ADR-001: Estrategia de obtención](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) · [ADR-005: Bitácora mensual](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Laboratorio:** [LAB-002: Portal SRI en Línea](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md)
- **Estándares:** [Estándares de seguridad](../../../../standards/security.md) · [Estándares de observabilidad](../../../../standards/observability.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/infrastructure/sri_portal/
│   ├── + captcha_waiter.py                    # espera con límite y reporte de estado
│   ├── + playwright_screenshot_capturer.py    # adaptador de captura
│   └── ~ playwright_portal_session.py         # usa la espera del captcha
└── tests/unit/
    └── + test_captcha_waiter.py               # resuelto, vencido a los 5 minutos
```

## Plan de implementación

- [ ] **IT-01** — Implementar la espera del captcha con límite de 5 minutos y reloj inyectable.
  Nunca se usa un servicio de resolución de captcha.
- [ ] **IT-02** — Avisar `awaiting_captcha` al empezar a esperar y `captcha_resolved` al resolverse.
- [ ] **IT-03** — Al vencer, lanzar `CAPTCHA_TIMEOUT` y registrar el evento `ERROR` con su captura mediante la bitácora.
- [ ] **IT-04** — Implementar el adaptador de `ScreenshotCapturer` con Playwright.
- [ ] **IT-05** — Escribir pruebas unitarias con reloj simulado: resuelto antes del límite y vencimiento.

## Observaciones

- Dependencia: TK-003 de esta historia y TK-003 de US-004 (puerto de captura).
