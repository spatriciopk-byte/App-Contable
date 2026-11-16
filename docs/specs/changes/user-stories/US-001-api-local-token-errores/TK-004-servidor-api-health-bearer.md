---
id: TK-004
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-004: Servidor de la API local con /health y autenticación Bearer

## Descripción

Construir la aplicación FastAPI en `interfaces/api/` con `GET /health` público, la dependencia que exige `Authorization: Bearer <token>` y consulta el `TokenValidator`, el arranque con uvicorn solo en `127.0.0.1` y el puerto `8765` configurable (variable `SRI_DESCARGAS_PORT` o argumento `--port`; el argumento prevalece). Si el puerto está ocupado, termina con un mensaje en español. El token nunca se registra en logs ni respuestas.

## Dependencias

- `TokenValidator` y `AnyTokenValidator` (TK-002) — validación inyectada en la aplicación.
- `ApiError` y los manejadores de error (TK-003) — respuestas `401` y `403` uniformes.
- `fastapi` y `uvicorn` (TK-001) — servidor y arranque.
- `sri_descargas.__version__` — versión que informa `/health`.

## Referencias

- **Arquitectura:** [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [API-002: salud del servicio](../../../../architecture/api-descargas/apis/API-002-salud-servicio.md#get-health) · [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md) · [FL-001: Arranque del servidor](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md#arranque-del-servidor) · [DG-002: Componentes de la API local](../../../../architecture/api-descargas/diagrams/DG-002-componentes-api.md)
- **Estándares:** [ADR-009: Documentación de la API](../../../../adr/ADR-009-documentacion-de-la-api.md) · [Manual de la API](../../../../manual-api/README.md) · [Estándares de API](../../../../standards/api.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de seguridad](../../../../standards/security.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── ~ __main__.py                          # arranca el servidor; conserva --version
│   └── interfaces/api/
│       ├── + settings.py                      # ServerSettings: puerto desde entorno o argumento
│       ├── + auth.py                          # dependencia Bearer con TokenValidator
│       ├── + app.py                           # create_app(settings, token_validator)
│       ├── + server.py                        # arranque con uvicorn en 127.0.0.1
│       └── routers/
│           ├── + __init__.py                  # resumen del paquete
│           └── + health.py                    # GET /health
└── tests/
    ├── ~ unit/test_main.py                    # adaptado al nuevo punto de entrada
    ├── ~ integration/test_cli.py              # adaptado al nuevo punto de entrada
    └── integration/api/
        ├── + test_health.py                   # /health sin token
        ├── + test_autenticacion_bearer.py     # 401 sin token y 401/403 con validador simulado
        └── + test_arranque_servidor.py        # solo 127.0.0.1, puerto configurable y ocupado
├── ~ docs/manual-api/README.md              # manual de uso y estado de disponibilidad
```

## Plan de implementación

- [ ] **IT-01** — Crear `ServerSettings` con el puerto por defecto `8765`, leído de `SRI_DESCARGAS_PORT` o `--port`.
  El host no es configurable: siempre `127.0.0.1`. Validar que el puerto sea un entero entre 1 y 65535.
- [ ] **IT-02** — Implementar la dependencia de autenticación Bearer que consulta el `TokenValidator`.
  Sin cabecera: `401 TOKEN_MISSING`. Resultado del validador → código y estado del catálogo (`401` o `403`).
- [ ] **IT-03** — Crear `create_app(settings, token_validator)` registrando los manejadores de errores y el router de `/health`.
  La aplicación recibe sus dependencias por inyección para poder sustituirlas en pruebas.
- [ ] **IT-04** — Implementar `GET /health` con `{"status": "ok", "version": ...}` sin exigir token.
- [ ] **IT-05** — Implementar el arranque con uvicorn en `127.0.0.1` y el mensaje en español si el puerto está ocupado.
  Registrar el arranque en la bitácora sin datos sensibles.
- [ ] **IT-06** — Adaptar `__main__.py` para arrancar el servidor y conservar `--version`; actualizar las pruebas existentes.
  Mantener `print()` solo en `__main__`.
- [ ] **IT-07** — Escribir pruebas de integración con `TestClient`: `/health`, Bearer, enlace a `127.0.0.1` y token ausente de logs.
  Usar `caplog` para comprobar que el token no aparece en ningún registro.
- [ ] **IT-08** — Documentar `/health`, la autenticación Bearer y la configuración de arranque en OpenAPI y en el manual; marcar `GET /health` como `Disponible`.
  Resumen, descripción, modelo de respuesta y ejemplo en OpenAPI; secciones 2, 3, 4 y 6.1 del manual con ejemplos verificados; actualizar el contrato técnico si cambia algo.
