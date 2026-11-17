---
type: progress
work: US-005
status: Done
kind: user-story
created: "2026-11-17 14:20"
updated: "2026-11-17 16:05"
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

<!-- unit:id=TK-002 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 14:40
**Finalizado:** 2026-11-17 14:52
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/infrastructure/sri_portal/portal_selectors.py
+ tests/unit/test_portal_selectors.py
```

**Notas:**
- `security/CR-004` ya estaba implementado en `scripts/arch/checks/security.py` y apuntaba a este módulo: pasó de «aún no hay código» a «centralizados» sin modificar el runner.
- `security/CR-006` (warning) avisa del dominio `srienlinea.sri.gob.ec` dentro de `portal_selectors.py`: choca con CR-004, que exige las URLs completas en ese módulo. No bloquea (`verify.py` da OK); queda pendiente decidir en `arch-manage` si CR-006 exceptúa ese módulo.

**Decisiones adicionales:**
- Los selectores de inicio de sesión se declaran como tuplas de candidatos en orden de preferencia; los de la consulta como un selector cada uno. Los valores de LAB-002 se reescribieron, sin importar del laboratorio.
- Los selectores del captcha no están en LAB-002 (nunca apareció un desafío visible); se añadirán en TK-004.

### TK-003: Adaptador Playwright de la sesión: Edge, sesión guardada y login de un solo intento

<!-- unit:id=TK-003 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 15:00
**Finalizado:** 2026-11-17 15:30
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/infrastructure/sri_portal/portal_login.py
+ src/sri_descargas/infrastructure/sri_portal/playwright_portal_session.py
+ tests/unit/test_portal_session_logic.py
```

**Notas:**
- La prueba contra el portal real (Edge, perfil persistente, login) queda **sin ejecutar**: es manual y usa las credenciales de desarrollo; no se tocó el `.env` ni se abrió el portal. El adaptador `launch_edge` y `playwright_portal_session.py` están fuera de la cobertura por configuración.
- `PlaywrightPortalSession` aún no se conecta a ningún ejecutor ni a `create_app`: la carpeta de perfiles y el `step_recorder` los inyectará quien arme la descarga real.

**Decisiones adicionales:**
- Las decisiones (sesión vigente, login de un solo intento, rechazo) viven en `portal_login.py` contra un protocolo `LoginPage`, para probarlas con una página simulada; `playwright_portal_session.py` solo abre el navegador y cierra.
- El perfil de Edge es una carpeta por identificación con nombre `sha256(identificación)[:16]`, que no revela la identificación.
- El rechazo se detecta, como en LAB-002, porque el campo de clave sigue visible tras enviar el formulario; el mensaje al usuario lleva la identificación parcialmente oculta y nunca texto del portal.
- Los pasos se registran con un `StepRecorder` opcional (`p01 sesion-guardada`, `p02 login`) para no atar la sesión a un `run_id` concreto.

### TK-004: Captcha: espera de 5 minutos, CAPTCHA_TIMEOUT y captura de error

<!-- unit:id=TK-004 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-17 15:40
**Finalizado:** 2026-11-17 16:05
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
+ src/sri_descargas/infrastructure/sri_portal/captcha_waiter.py
+ src/sri_descargas/infrastructure/sri_portal/playwright_screenshot_capturer.py
~ src/sri_descargas/infrastructure/sri_portal/playwright_portal_session.py
~ src/sri_descargas/infrastructure/sri_portal/portal_selectors.py
+ tests/unit/test_captcha_waiter.py
```

**Notas:**
- Los selectores del desafío del captcha (`CAPTCHA_SELECTORS`) **no están verificados**: LAB-002 nunca vio un desafío visible. Son los marcos habituales de reCAPTCHA y hay que confirmarlos a mano contra el portal real.
- Falta conectar en el arranque (cuando exista el ejecutor real de la descarga): `MonthlyAuditLog(..., screenshot_capturer=capturer)` y `PlaywrightPortalSession(..., page_hook=capturer.attached, step_recorder=...)` con el mismo `PlaywrightScreenshotCapturer`; hoy `create_app` no lo cablea.

**Decisiones adicionales:**
- El capturador de pantalla no recibe la página al construirse (la bitácora nace antes que el navegador): la sesión se la adjunta con `page_hook=capturer.attached` mientras el navegador está abierto; fuera de eso `capture` lanza `RuntimeError`, que la bitácora ya registra como motivo.
- La espera usa el `Clock` del sistema y un `sleep` inyectables; sondea cada segundo y el límite (300 s) se mide con el reloj, no con el número de sondeos.
- El captcha se espera tras iniciar sesión dentro de la sesión; `CaptchaWaiter` queda reutilizable para que el listado (US-006) lo use tras pulsar «Consultar», donde LAB-002 vio dispararse el reCAPTCHA.
- El vencimiento registra primero el evento `ERROR` (que dispara la captura con la página aún abierta) y después lanza `CAPTCHA_TIMEOUT`.
