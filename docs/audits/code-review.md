# Code Review — US-005-sesion-reutilizable-portal

**Veredicto:** ✅ Aprobado — sin hallazgos bloqueantes; solo observaciones menores.
**Fecha:** 2026-11-17 16:30
**Rama:** feature/US-005-sesion-reutilizable-portal
**Commit:** a3978a7
**Modo:** default
**Diff:** main @5253647 — 17 archivos, +1324/−17 líneas (incluye pruebas y especificaciones)

## Resumen

Se revisó el diff de la rama contra `main`: `PortalCredentials`, el puerto `PortalSession`, el módulo de URLs y selectores, la lógica de login (`portal_login.py`), la sesión con Playwright, la espera del captcha, el capturador de pantalla y sus pruebas. El diseño respeta las capas y la intención de la US-005; solo hay observaciones menores no bloqueantes.

## Intención detectada

[US-005](../specs/changes/user-stories/US-005-sesion-reutilizable-portal/README.md): ofrecer una sesión del portal SRI en Línea reutilizable detrás de un puerto, que reutiliza la sesión guardada, inicia sesión con un solo intento, espera hasta 5 minutos al captcha (resuelto por una persona), no guarda la clave, centraliza URLs y selectores y cierra siempre el navegador (ADR-001, ADR-005, ADR-007).

## Hallazgos

Leyenda de severidad: `🔴` Crítico · `🟠` Mayor · `🟡` Menor · `💡` Sugerencia · `✅` Limpio.

### Análisis semántico (intención)

✅ Limpio: cada criterio se implementa. El login hace un único envío y el rechazo termina en `SRI_CREDENTIALS_REJECTED` sin reintento, el captcha vence a los 300 s con `CAPTCHA_TIMEOUT` y evento `ERROR` previo (que dispara la captura), y el navegador se cierra con `ExitStack` en cualquier salida.

- 🟡 `[ISO-25010: Fiabilidad]` Selectores del captcha sin verificar — **Qué:** `CAPTCHA_SELECTORS` son los marcos habituales de reCAPTCHA; LAB-002 nunca vio un desafío visible. **Por qué:** si el selector no coincide, un captcha real no se detectaría y el trabajo seguiría con la página bloqueada. **Impacto:** AC-002 depende de ellos con el portal real. **Sugerencia:** confirmarlos a mano la primera vez que aparezca un captcha y registrarlo en LAB-002. Ya consta en `progress.md`.

### Arquitectura y diseño

✅ Limpio: la aplicación solo conoce el puerto genérico `PortalSession[PageT]`, la lógica de decisión se prueba contra un protocolo `LoginPage` sin navegador, y el reloj, la espera, el navegador y el registro de pasos se inyectan.

- 🟡 `[ISO-25010: Eficiencia en el desempeño]` Espera acumulada al reutilizar la sesión — **Qué:** `first_visible` espera hasta 8 s por cada selector candidato del usuario; con sesión vigente (ninguno aparece) son hasta 16 s antes de concluir que no hay login. **Por qué:** retrasa cada trabajo con sesión guardada. **Impacto:** solo latencia. **Sugerencia:** esperar una sola vez con un selector combinado (`", ".join(...)`) o acortar la espera para los candidatos secundarios.
- 🟡 `[ISO-25010: Mantenibilidad]` Selectores y dominio en un mismo módulo vs. `security/CR-006` — **Qué:** `portal_selectors.py` debe contener las URLs completas (CR-004) y por eso `verify.py` avisa por CR-006. **Por qué:** dos estándares se contradicen y el aviso se normalizará. **Sugerencia:** decidir con `arch-manage` que CR-006 exceptúe ese módulo.
- 💡 `[ISO-25010: Seguridad]` Excepciones de Playwright — **Qué:** un error de `fill` podría traer la clave en el registro de llamadas de Playwright. **Por qué:** hoy `RunDownloadJob` solo registra el tipo del error y devuelve un mensaje fijo, lo que lo evita. **Sugerencia:** mantener esa regla cuando se conecte la sesión al ejecutor real y cubrirla con una prueba.

### Dimensiones no evaluadas

Ninguna.

### Feedback adicional

Buenas decisiones: `PortalCredentials` bloquea `repr`, `str`, `pickle` y `copy`; el nombre del perfil de Edge es un hash que no revela la identificación; la ausencia del navegador al capturar se reporta con un `RuntimeError` que la bitácora ya sabe registrar. El adaptador no está conectado todavía a ningún ejecutor ni a `create_app`, como se anotó en `progress.md`.

## Próximas acciones

Sin acciones pendientes bloqueantes. Opcionales: las tres observaciones 🟡 y la 💡, para cuando se conecte el ejecutor real de la descarga.

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=262086201c301efc6c262e967441c5a13ade21f7 · base=5253647 · generated=2026-11-17 -->
