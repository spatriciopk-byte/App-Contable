---
id: TK-003
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-003: Catálogo de errores y formato único de respuesta de error

## Descripción

Definir el catálogo de códigos de error y convertir toda excepción de la API en la respuesta `{"error": {"code", "message", "details"?}}` con mensaje en español, sin trazas internas: errores de la aplicación, validación de entrada (`422`), ruta inexistente (`404 ROUTE_NOT_FOUND`), método no permitido (`405 METHOD_NOT_ALLOWED`) y error inesperado (`500 INTERNAL_ERROR`). El catálogo se extiende agregando entradas, sin modificar los manejadores.

## Dependencias

- `fastapi` y `starlette` — manejadores de excepciones del servidor.
- `enum.StrEnum` — catálogo de códigos en el dominio, sin librerías de terceros.
- Tabla de código → estado HTTP y mensaje en español — registro extensible.

## Referencias

- **Arquitectura:** [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md) · [API-001: crear trabajo](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#post-downloads)
- **Estándares:** [Estándares de API](../../../../standards/api.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   └── + error_codes.py                  # ErrorCode con el catálogo completo
│   └── interfaces/api/
│       ├── + __init__.py                     # resumen del paquete
│       └── + errors.py                       # ApiError, registro código→HTTP y manejadores
└── tests/unit/
    └── + test_api_errors.py                  # formato, códigos y ausencia de trazas
```

## Plan de implementación

- [ ] **IT-01** — Definir `ErrorCode` en el dominio con todos los códigos de la sección 8.1 del SRS-001.
  Incluye los de token, trabajos, `ROUTE_NOT_FOUND`, `METHOD_NOT_ALLOWED`, `INTERNAL_ERROR` y los de ejecución (`SRI_CREDENTIALS_REJECTED`, `SRI_UNAVAILABLE`, `CAPTCHA_TIMEOUT`, `STORAGE_ERROR`).
- [ ] **IT-02** — Crear el registro que asocia cada código con su estado HTTP y su mensaje en español por defecto.
  Un código nuevo se agrega al registro sin tocar los manejadores.
- [ ] **IT-03** — Definir `ApiError(code, message, details)` y construir el cuerpo `{"error": {...}}`.
- [ ] **IT-04** — Registrar manejadores para `ApiError`, validación de FastAPI (`INVALID_PARAMETERS`), `404`, `405` y excepciones no controladas (`INTERNAL_ERROR`).
  El `500` no incluye trazas ni detalles internos.
- [ ] **IT-05** — Escribir pruebas unitarias del formato y de cada código del catálogo.
  Verificar que el mensaje esté en español y que no aparezcan trazas.
