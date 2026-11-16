---
name: Estándares de API
domain: api
status: Active
last_update: 2026-11-16
source_adrs: [ADR-006, ADR-009, ADR-011]
tags: [api, http, fastapi, autenticacion, errores, privacidad, documentacion, manual, openapi, cors, hosts]
---

# Estándares de API

Reglas de la API HTTP local que expone el motor, definida en
[ADR-006](../adr/ADR-006-api-http-local-fastapi.md). El código vive en
`src/sri_descargas/interfaces/api/`.

## Autenticación Bearer
**ID:** autenticacion-bearer
**Estado:** Active

Todo endpoint, salvo `GET /health`, **DEBE** exigir la cabecera `Authorization: Bearer <token>` y validarla
mediante el puerto `TokenValidator`. Sin token, o con token inválido, expirado o revocado, la API **DEBE**
responder `401` con el código de error correspondiente.

### Excepciones
`GET /health` es público para comprobar que el servicio está vivo.

## Formato único de error
**ID:** formato-error
**Estado:** Active

Toda respuesta de error **DEBE** tener la forma `{"error": {"code": "<CODIGO_EN_INGLES>", "message":
"<mensaje en español>"}}` (PUEDE añadir un campo `details` con información adicional), con un `code` del catálogo definido en ADR-006: `TOKEN_MISSING`, `TOKEN_INVALID`, `TOKEN_EXPIRED`,
`TOKEN_REVOKED`, `SESSION_INVALID`, `SESSION_EXPIRED`, `INSUFFICIENT_PERMISSIONS`, `INVALID_PARAMETERS`, `HOST_NOT_ALLOWED`,
`JOB_IN_PROGRESS`, `JOB_ALREADY_FINISHED`, `JOB_NOT_RETRYABLE`, `JOB_NOT_FOUND`, `ROUTE_NOT_FOUND`,
`METHOD_NOT_ALLOWED`, `INTERNAL_ERROR` y, en el campo `error` de un trabajo `FAILED`,
`SRI_CREDENTIALS_REJECTED`, `SRI_UNAVAILABLE`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR` e `INTERNAL_ERROR`. Las
respuestas de rutas inexistentes y de métodos no permitidos **DEBEN** usar este mismo formato. Una respuesta de error **NO
DEBE** exponer trazas internas.

### Excepciones
Ninguna.

## Sin secretos en logs ni respuestas
**ID:** sin-secretos-en-logs
**Estado:** Active

El token y la clave del SRI **NO DEBEN** escribirse en logs, bitácora ni respuestas de la API; el RUC
**DEBE** mostrarse parcialmente oculto en logs y bitácora.

### Excepciones
Las rutas de salida del resumen de un trabajo que devuelve la API al llamador local contienen la
identificación completa, porque la respuesta va solo a la aplicación que la envió.

## Documentación de la API
**ID:** documentacion-api
**Estado:** Active

Cada endpoint nuevo o modificado **DEBE** actualizar, en el mismo cambio, el manual de uso
([`docs/manual-api/README.md`](../manual-api/README.md)), el contrato técnico
([`docs/architecture/api-descargas/`](../architecture/api-descargas/README.md)) y su documentación OpenAPI. El
manual **DEBE** explicar, para cada endpoint, para qué sirve, sus entradas con tipos y reglas, las respuestas, los
errores posibles y ejemplos. Todo endpoint registrado **DEBE** tener en OpenAPI resumen, descripción, modelos de
entrada y de respuesta y ejemplos, y todo código del catálogo de errores **DEBE** figurar en el manual.

### Excepciones
Ninguna.

## Hosts y orígenes permitidos
**ID:** hosts-y-cors
**Estado:** Active

La API **DEBE** rechazar con un error toda petición cuya cabecera `Host` no figure en `[inbound]
allowed_hosts` de `config/allowlist.<ambiente>.toml`, y **DEBE** responder con cabeceras
CORS solo a los orígenes de `[cors] allowed_origins`; con esa lista vacía **NO DEBE** permitir ningún origen.
El valor `*` **NO DEBE** aceptarse. Los cambios de las listas se aplican al reiniciar el motor.

### Excepciones
Ninguna.

## Criterios de cumplimiento

| ID | Requisito | Descripción | Automatizable | Enfoque | Verificación |
|----|-----------|-------------|---------------|---------|--------------|
| CR-001 | autenticacion-bearer | Todo endpoint salvo `/health` **DEBE** responder `401` sin token Bearer válido (prueba pytest sobre las rutas) | yes | bloqueante | [tests/integration/api/test_cr001_bearer_en_todas_las_rutas.py](../../tests/integration/api/test_cr001_bearer_en_todas_las_rutas.py) |
| CR-002 | formato-error | Toda respuesta de error **DEBE** usar `{"error": {"code", "message"}}` con un código del catálogo (prueba pytest) | yes | bloqueante | [tests/integration/api/test_cr002_formato_error_unico.py](../../tests/integration/api/test_cr002_formato_error_unico.py) |
| CR-003 | sin-secretos-en-logs | El token y la clave del SRI **NO DEBEN** aparecer en logs ni respuestas (revisión de código) | no | warning | Pending |
| CR-004 | documentacion-api | Todo endpoint registrado en la aplicación **DEBE** figurar en el manual de uso (método y ruta) (prueba pytest) | yes | bloqueante | [tests/integration/api/test_cr004_endpoints_en_manual.py](../../tests/integration/api/test_cr004_endpoints_en_manual.py) |
| CR-005 | documentacion-api | Todo código del catálogo de errores (`ErrorCode`) **DEBE** figurar en el manual de uso (prueba pytest) | yes | bloqueante | [tests/integration/api/test_cr005_errores_en_manual.py](../../tests/integration/api/test_cr005_errores_en_manual.py) |
| CR-006 | documentacion-api | Todo endpoint **DEBE** tener en `/openapi.json` resumen, descripción, modelos de entrada y de respuesta y ejemplos (prueba pytest) | yes | bloqueante | [tests/integration/api/test_cr006_openapi_completo.py](../../tests/integration/api/test_cr006_openapi_completo.py) |
| CR-007 | documentacion-api | El manual y el contrato técnico **DEBEN** actualizarse en el mismo cambio que el endpoint (revisión de código) | no | warning | Pending |
| CR-008 | hosts-y-cors | Una petición con `Host` fuera de `allowed_hosts` **DEBE** rechazarse con error (prueba pytest con `TestClient`) | yes | bloqueante | [tests/integration/api/test_cr008_host_no_permitido.py](../../tests/integration/api/test_cr008_host_no_permitido.py) |
| CR-009 | hosts-y-cors | La API **DEBE** responder con cabeceras CORS solo a los orígenes de `allowed_origins`, y a ninguno con la lista vacía (prueba pytest) | yes | bloqueante | [tests/integration/api/test_cr009_cors_solo_origenes_listados.py](../../tests/integration/api/test_cr009_cors_solo_origenes_listados.py) |

## Referencias

- [ADR-006: API HTTP local con FastAPI para invocar el bot](../adr/ADR-006-api-http-local-fastapi.md)
- [ADR-011: Lista blanca editable de orígenes CORS, hosts entrantes y dominios salientes](../adr/ADR-011-lista-blanca-cors-hosts-dominios.md) — origen de `CR-008` y `CR-009`.
- [Manual de uso de la API](../manual-api/README.md) · [Estándares de seguridad](security.md) · [Estándares de pruebas](testing.md)
