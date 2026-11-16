# Revisión de código — US-001-api-local-token-errores

**Veredicto:** ✅ Aprobado
**Fecha:** 2026-11-16
**Rama:** feature/US-001-api-local-token-errores (base `main`, 59887b4)
**Commit:** b6eb510
**Modo:** default
**Intención:** [US-001](../specs/changes/user-stories/US-001-api-local-token-errores/README.md) (AC-001 a AC-012)

## Resumen

El cambio entrega la base de la API local: servidor solo en `127.0.0.1`, `GET /health`, autenticación Bearer detrás del puerto `TokenValidator`, catálogo de errores con formato único y arranque configurable. El código hace lo que pide la historia, respeta las capas (el dominio no importa FastAPI ni librerías de terceros) y deja los puntos de extensión que pidió el proyecto. No hay hallazgos bloqueantes: solo dos observaciones menores.

## Evaluación por dimensión

| Dimensión | Estado | Comentario |
| --------- | ------ | ---------- |
| Intención | ✅ Evaluada | Cada criterio de aceptación tiene su implementación; no hay efectos colaterales no pedidos. |
| Arquitectura y diseño | ✅ Evaluada | Puerto en `application/ports`, implementación en `infrastructure/auth`, FastAPI solo en `interfaces/api`. |
| Feedback | ✅ Evaluada | Ver observaciones. |

Lo que está bien hecho y conviene mantener:

- **Extensibilidad real** (ADR-007): `VALIDATION_ERROR_CODES` y `ERROR_REGISTRY` son tablas; sumar un resultado de validación o un código de error es agregar una entrada, sin tocar manejadores ni endpoints. El validador se inyecta por `create_app`.
- **Seguridad**: el token no se registra ni se devuelve; el manejador de errores inesperados registra solo el tipo de la excepción, y los errores de validación no repiten los valores recibidos. El host no es configurable.
- **Fiabilidad**: `auto_error=False` permite que todo error use el formato único, incluidos 404, 405 y 500.

## Hallazgos

### 🟡 Menor — Fiabilidad: comprobación del puerto y arranque no son atómicos

`ensure_port_available` abre y cierra un socket antes de que `uvicorn.run` haga su propio `bind`. Entre ambos otro proceso podría tomar el puerto y uvicorn fallaría con su mensaje en inglés en lugar del mensaje en español.
**Por qué importa poco:** es una ventana de milisegundos en un equipo de un solo usuario, y la comprobación cubre el caso real (puerto ya ocupado).
**Sugerencia:** si algún día molesta, capturar `SystemExit`/`OSError` alrededor de `uvicorn.run` y traducirlo a `ServerStartError`.

### 💡 Sugerencia — Mantenibilidad: códigos sin uso todavía

`ErrorCode` y `ERROR_REGISTRY` ya incluyen los códigos de trabajos y de ejecución (`JOB_*`, `SRI_*`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR`) que usarán US-002 y US-003. Es coherente con el catálogo documentado en el manual y el contrato, y una prueba los valida contra la documentación; solo conviene que cada código sin uso se vaya consumiendo en las historias siguientes para que el catálogo no acumule entradas muertas.

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=618f481bd635c07448b055875e6fa1e31bf12ee8 · base=59887b4 · generated=2026-11-16 -->
