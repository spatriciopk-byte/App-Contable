---
id: US-005
type: user-story
status: Ready
created: 2026-11-17
updated: 2026-11-17
repositories: [App-Contable]
invest: { met: 5, partial: 1, not_met: 0, total: 6 }
dor: { met: 5, partial: 0, not_met: 0, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-005: Sesión reutilizable del portal SRI en Línea

## Descripción

**COMO** aplicación consumidora del motor de descargas
**QUIERO** que el motor inicie sesión en el portal SRI en Línea con la identificación y la clave del cliente, reutilizando la sesión guardada y esperando el captcha cuando aparezca
**PARA** poder consultar los comprobantes recibidos sin repetir el inicio de sesión y sin que el captcha ni las credenciales rechazadas dejen el trabajo en un estado confuso.

## Contexto

Materializa FR-002 y FR-018. La sesión se ofrece como una capacidad **reutilizable** detrás de un puerto (`PortalSession`), para que el listado de cualquier tipo de comprobante (y futuras consultas del portal) la use sin volver a implementar el login. La automatización usa Microsoft Edge con Playwright (`channel="msedge"`, [ADR-001](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md)). El captcha lo resuelve siempre una persona: no se usa ningún servicio de resolución. El comportamiento observado del login está en [LAB-002](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md); `src/` no importa del laboratorio, su aprendizaje se reescribe con pruebas.

## Fuera de alcance

- El listado y la descarga de comprobantes: [US-006](../US-006-listado-claves-por-tipo/README.md) y siguientes.
- Resolver el captcha de forma automática (prohibido).

## Reglas de negocio

- **BR-01:** El sistema DEBE procesar un solo cliente por trabajo y un solo trabajo a la vez, y NO DEBE guardar sus credenciales; la aplicación consumidora DEBE enviarlas en cada trabajo. → verificado por AC-003

## Criterios de aceptación

- **AC-001 (Integraciones):** El sistema DEBE ofrecer una sesión del portal reutilizable mediante un puerto, que inicia sesión con la identificación y la clave del cliente y reutiliza la sesión guardada de esa identificación si sigue vigente (al abrir «Comprobantes electrónicos recibidos» no aparece el formulario de inicio de sesión). ← SRS-001 AC-002
- **AC-002 (Flujos de proceso):** Si aparece un captcha, el sistema DEBE pasar el trabajo a `AWAITING_CAPTCHA` y esperar hasta 5 minutos a que una persona lo resuelva en la ventana de Edge; si no se resuelve, DEBE terminar el trabajo en `FAILED` con `CAPTCHA_TIMEOUT`, registrando un evento de error con su captura. ← SRS-001 AC-002
- **AC-003 (Reglas de negocio):** Si el portal rechaza la identificación o la clave, el sistema DEBE hacer un solo intento de inicio de sesión y terminar el trabajo en `FAILED` con `SRI_CREDENTIALS_REJECTED` y un mensaje en español, sin reintentar, para no bloquear la cuenta del cliente. ← SRS-001 AC-024
- **AC-004 (Seguridad):** El sistema NO DEBE guardar la clave del SRI (ni en archivos, ni en el perfil del navegador, ni en logs ni en respuestas) y NO DEBE usar servicios de resolución de captcha. ← SRS-001 NFR-004 (AC-018), ADR-001
- **AC-005 (Mantenibilidad):** Todas las URLs y los selectores del portal DEBEN definirse en un único módulo (`security/CR-004`). ← SRS-001 AC-020
- **AC-006 (Fiabilidad):** El sistema DEBE cerrar el navegador y liberar la sesión al terminar, fallar o cancelarse el trabajo. ← SRS-001 AC-023, AC-032
- **AC-007 (Mantenibilidad):** La sesión DEBE poder usarla cualquier consulta del portal sin modificar su implementación (por ejemplo, el listado de cualquier tipo de comprobante). ← ADR-007

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **Laboratorio:** [LAB-002: Portal SRI en Línea](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md)
- **Decisión:** [ADR-001](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) · [ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md)

## Observaciones

- **Resuelto:** [LAB-002](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md) confirmó que el captcha es un reCAPTCHA invisible que se dispara al consultar y que el perfil persistente reutiliza la sesión sin volver a mostrar el formulario de inicio de sesión.
- Dependencia: [US-004](../US-004-bitacora-mensual-bot/README.md) (bitácora y capturas de error).
- Las pruebas usan un doble del puerto; la prueba contra el portal real es manual y con credenciales de `%USERPROFILE%\.app-contable\.env`.
