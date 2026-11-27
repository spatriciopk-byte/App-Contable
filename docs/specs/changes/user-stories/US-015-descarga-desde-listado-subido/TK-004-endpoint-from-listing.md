---
id: TK-004
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-004: Endpoint POST /v1/downloads/from-listing

## Descripción

Exponer `POST /v1/downloads/from-listing`, que recibe por `multipart/form-data` el listado `.txt` del SRI, `download_mode` y, opcionalmente, `identification`, y traduce el caso de uso de TK-003 al formato único de error de la API. Exige el token Bearer, responde `202` con el identificador y la ubicación del trabajo, y rechaza con `413` un archivo mayor al límite configurable (5 MB por defecto). No guarda el archivo ni registra su contenido.

## Dependencias

- `CreateDownloadFromListing` (TK-003) — caso de uso invocado por la ruta.
- Router `downloads` y `CreateDownloadResponse` ([`downloads.py`](../../../../../src/sri_descargas/interfaces/api/routers/downloads.py)) — ruta hermana y esquema de respuesta reutilizado.
- `ApiError`, `ErrorCode` y la tabla de códigos HTTP — traducción de errores.
- `AppSettings` ([`app_settings.py`](../../../../../src/sri_descargas/infrastructure/config/app_settings.py)) — límite de tamaño configurable.
- `python-multipart` — librería que FastAPI necesita para recibir archivos; es nueva y debe declararse en `pyproject.toml`, `requirements.txt` y `requirements-dev.txt`.

## Referencias

- **Arquitectura:** [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-009: Documentación de la API](../../../../adr/ADR-009-documentacion-de-la-api.md) · [ADR-010: Estructura por tipo de archivo y configuración por entorno](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md)
- **Contrato:** [API-001: trabajos de descarga](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md) · [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md)
- **Estándares:** [Estándares de API](../../../../standards/api.md) · [Estándares de seguridad](../../../../standards/security.md) · [Estándares de observabilidad](../../../../standards/observability.md) · [Estándares de dependencias y entorno](../../../../standards/devops.md)

## Archivos afectados

```text
App-Contable/
├── pyproject.toml                              # ~ python-multipart
├── requirements.txt                            # ~ python-multipart congelado
├── requirements-dev.txt                        # ~ python-multipart congelado
├── src/sri_descargas/
│   ├── infrastructure/config/
│   │   └── ~ app_settings.py                   # límite de tamaño del listado
│   └── interfaces/api/
│       ├── ~ app.py                            # compone el caso de uso y el límite
│       ├── ~ errors.py                         # códigos HTTP de los errores nuevos y 413
│       ├── routers/~ downloads.py              # ruta from-listing
│       └── schemas/~ downloads.py              # formulario y OpenAPI
└── tests/integration/api/
    └── + test_from_listing.py                  # 202, 401, 409, 413 y 422 con TestClient
```

## Plan de implementación

- [x] **IT-01** — Declarar `python-multipart` en `pyproject.toml` y congelarlo en `requirements.txt` y `requirements-dev.txt`.
- [x] **IT-02** — Añadir a `AppSettings` el límite de tamaño del listado (5 MB por defecto) configurable por entorno.
- [x] **IT-03** — Implementar la ruta con `UploadFile` y `Form`, protegida por `require_token`; leer el archivo con tope de tamaño y responder `413` si lo supera, sin conservarlo.
- [x] **IT-04** — Traducir los errores de TK-003 y `JobInProgressError` al formato único de error con sus códigos HTTP (`422` y `409`), y responder `202` con `Location` y `CreateDownloadResponse`.
- [x] **IT-05** — Documentar la ruta en OpenAPI con su resumen, entradas, respuestas y errores en español.
- [x] **IT-06** — Registrar en la bitácora que se recibió un listado sin su contenido y con el RUC parcialmente oculto.
- [x] **IT-07** — Escribir pruebas de integración con `TestClient`: éxito, token ausente o inválido, trabajo activo, archivo grande, formato inválido, sin claves, varios clientes e `identification` que no coincide.

## Observaciones

- La instalación de `python-multipart` requiere la confirmación del usuario al implementar (AGENTS.md).
