---
id: US-001
type: user-story
status: Ready
created: 2026-11-16
updated: 2026-11-16
repositories: [App-Contable]
invest: { met: 6, partial: 0, not_met: 0, total: 6 }
dor: { met: 5, partial: 0, not_met: 0, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-001: Servidor de API local con token Bearer y errores uniformes

## Descripción

**COMO** aplicación consumidora del motor de descargas (o desarrollador que prueba desde Postman)
**QUIERO** un servidor HTTP local que exija un token Bearer y responda todos los errores con un formato único
**PARA** poder invocar el motor de forma segura desde otra aplicación y distinguir con precisión qué falló.

## Contexto

Es la base de la API de [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md): hoy el motor solo imprime
su versión. En esta versión cualquier token no vacío es válido, pero la validación real (expiración,
revocación, sesión, permisos) llegará después; por eso el token se valida mediante un puerto
`TokenValidator` y los estados de error ya quedan definidos y probados con un validador simulado
([ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md): extensible sin modificar lo existente).
Los códigos `SESSION_INVALID` y `SESSION_EXPIRED` se refieren a la sesión de la aplicación que emitió el token, no a la del SRI.

## Fuera de alcance

- Los endpoints de trabajos de descarga: se abordan en [US-002](../US-002-crear-consultar-trabajos-descarga/README.md) y [US-003](../US-003-cancelar-reintentar-trabajos/README.md).
- La validación real del token (emisión, expiración, revocación, permisos): diferida (SRS-001, 2.6).
- Exponer la API fuera del propio equipo.

## Criterios de aceptación

- **AC-001 (Seguridad):** Por defecto el servidor DEBE escuchar solo en `127.0.0.1`; el host y el puerto DEBEN poder cambiarse con `SRI_DESCARGAS_HOST` y `SRI_DESCARGAS_PORT`, y el servidor DEBE atender solo las peticiones cuya cabecera `Host` figure en `[inbound] allowed_hosts` de `config/allowlist.toml` (por defecto `127.0.0.1` y `localhost`), responder con CORS solo a los orígenes de `allowed_origins` (lista vacía: ninguno, y nunca `*`) y rechazar toda otra petición. ← SRS-001 AC-031
  Casos de prueba: [TC-001](./test-cases/TC-001-servidor-solo-loopback-happy.md) · [TC-002](./test-cases/TC-002-servidor-conexion-externa-error.md) · [TC-025](./test-cases/TC-025-host-no-permitido-error.md) · [TC-026](./test-cases/TC-026-cors-origen-permitido-happy.md) · [TC-027](./test-cases/TC-027-cors-origen-no-permitido-error.md) · [TC-028](./test-cases/TC-028-cors-lista-vacia-limite.md) · [TC-029](./test-cases/TC-029-host-configurable-por-entorno-happy.md) · [TC-030](./test-cases/TC-030-host-o-puerto-invalido-error.md) · [TC-031](./test-cases/TC-031-allowlist-invalida-error.md)
- **AC-002 (Integraciones):** `GET /health` DEBE responder `200` con la versión del motor y el estado del servicio, sin exigir token. ← SRS-001 AC-028
  Casos de prueba: [TC-003](./test-cases/TC-003-health-sin-token-happy.md) · [TC-004](./test-cases/TC-004-health-authorization-invalida-limite.md)
- **AC-003 (Seguridad):** Todo endpoint, salvo `GET /health`, DEBE exigir la cabecera `Authorization: Bearer <token>`; sin ella DEBE responder `401` con el código `TOKEN_MISSING`. ← SRS-001 AC-029
  Casos de prueba: [TC-005](./test-cases/TC-005-ruta-protegida-token-valido-happy.md) · [TC-006](./test-cases/TC-006-ruta-protegida-sin-token-error.md) · [TC-007](./test-cases/TC-007-ruta-protegida-esquema-vacio-limite.md)
- **AC-004 (Seguridad):** El sistema DEBE validar el token mediante el puerto `TokenValidator` y, en esta versión, DEBE aceptar cualquier token no vacío. ← SRS-001 AC-029
  Casos de prueba: [TC-008](./test-cases/TC-008-token-no-vacio-aceptado-happy.md) · [TC-009](./test-cases/TC-009-token-vacio-o-espacios-limite.md)
- **AC-005 (Seguridad):** Cuando el `TokenValidator` indique token inválido, expirado, revocado, sesión inválida, sesión expirada o permisos insuficientes, el sistema DEBE responder `401` con `TOKEN_INVALID`, `TOKEN_EXPIRED`, `TOKEN_REVOKED`, `SESSION_INVALID` o `SESSION_EXPIRED`, o `403` con `INSUFFICIENT_PERMISSIONS`, respectivamente. ← SRS-001 AC-029
  Casos de prueba: [TC-010](./test-cases/TC-010-validador-rechaza-token-error.md) · [TC-011](./test-cases/TC-011-validador-sesion-invalida-error.md) · [TC-012](./test-cases/TC-012-validador-permisos-insuficientes-error.md)
- **AC-006 (Salidas del sistema):** Toda respuesta de error DEBE tener la forma `{"error": {"code": "...", "message": "..."}}`, con `code` del catálogo de la sección 8.1 del SRS y `message` en español. ← SRS-001 AC-030
  Casos de prueba: [TC-013](./test-cases/TC-013-error-formato-unico-happy.md) · [TC-014](./test-cases/TC-014-error-detalle-opcional-limite.md)
- **AC-007 (Salidas del sistema):** Ante un error inesperado, el sistema DEBE responder `500` con `INTERNAL_ERROR` y NO DEBE exponer trazas ni detalles internos. ← SRS-001 AC-030
  Casos de prueba: [TC-015](./test-cases/TC-015-error-inesperado-sin-trazas-error.md)
- **AC-008 (Seguridad):** El token NO DEBE escribirse en logs, bitácora ni respuestas. ← SRS-001 AC-018
  Casos de prueba: [TC-016](./test-cases/TC-016-token-no-aparece-en-logs-error.md)
- **AC-010 (Integraciones):** El servidor DEBE escuchar por defecto en el puerto `8765` y el puerto DEBE poder cambiarse mediante una variable de entorno o un argumento al arrancar; si el puerto está ocupado, DEBE terminar con un mensaje en español. ← SRS-001 AC-028
  Casos de prueba: [TC-018](./test-cases/TC-018-puerto-por-defecto-happy.md) · [TC-019](./test-cases/TC-019-puerto-configurable-limite.md) · [TC-020](./test-cases/TC-020-puerto-ocupado-error.md)
- **AC-011 (Salidas del sistema):** Una ruta inexistente DEBE responder `404` con `ROUTE_NOT_FOUND` y un método no permitido `405` con `METHOD_NOT_ALLOWED`, ambos con el formato único de error. ← SRS-001 AC-030
  Casos de prueba: [TC-021](./test-cases/TC-021-ruta-inexistente-error.md) · [TC-022](./test-cases/TC-022-metodo-no-permitido-error.md)
- **AC-009 (Mantenibilidad):** Sustituir el `TokenValidator` por otro DEBE requerir solo registrar la nueva implementación, sin modificar los endpoints ni los casos de uso. ← ADR-007
  Casos de prueba: [TC-017](./test-cases/TC-017-sustituir-validador-sin-tocar-endpoints-happy.md)

- **AC-012 (Mantenibilidad):** Todo endpoint DEBE documentarse en el manual de uso (para qué sirve, entradas con tipos, respuestas, errores y ejemplos) y en OpenAPI (resumen, descripción, modelos y ejemplos), y todo código del catálogo de errores DEBE figurar en el manual. ← ADR-009
  Casos de prueba: [TC-023](./test-cases/TC-023-endpoints-documentados-en-manual-happy.md) · [TC-024](./test-cases/TC-024-codigos-de-error-en-manual-limite.md)

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **Documentación técnica:** [API-002: Salud del servicio](../../../../architecture/api-descargas/apis/API-002-salud-servicio.md#get-health) · [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md) · [DG-002: Componentes de la API local](../../../../architecture/api-descargas/diagrams/DG-002-componentes-api.md)
- **Manual de uso:** [Manual de la API](../../../../manual-api/README.md)
- **Decisiones y estándares:** [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) · [ADR-009](../../../../adr/ADR-009-documentacion-de-la-api.md) · [estándares de API](../../../../standards/api.md)

## Observaciones

- **Actualización 2026-11-16 (host configurable y lista blanca):** AC-001 deja de fijar el host, según NFR-007 del SRS-001, [ADR-010](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md) y [ADR-011](../../../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md). Lo implementado hoy (host fijo) se adapta en [WI-002](../../work-items/WI-002-configuracion-por-environment/README.md) y [WI-003](../../work-items/WI-003-lista-blanca-cors-hosts-dominios/README.md); hasta entonces AC-001 se cumple solo con la configuración por defecto.
- **Pendiente de revisión por el cambio de AC-001:** los casos [TC-001](./test-cases/TC-001-servidor-solo-loopback-happy.md) y [TC-002](./test-cases/TC-002-servidor-conexion-externa-error.md) (afirman «host no configurable»), [TK-004](./TK-004-servidor-api-health-bearer.md) (IT-05 «uvicorn solo en `127.0.0.1`», «el host no es configurable») y las líneas de [criteria-coverage.md](./criteria-coverage.md) y [progress.md](./progress.md) que repiten esa regla. Se revisan con `/test-define` y en los WI; no se reescriben aquí.
- Las dependencias `fastapi` y `uvicorn` se agregan al implementar, con confirmación del usuario, en `pyproject.toml`, `requirements.txt` y `requirements-dev.txt`.
- El formato de `GET /health` (`{"status": "ok", "version"}`) y los demás detalles propuestos en el contrato técnico se confirman al planificar.
- El código vive en `src/sri_descargas/interfaces/api/`; los identificadores van en inglés y cada archivo empieza con su resumen en español.
