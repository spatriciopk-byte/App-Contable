---
id: TK-005
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-005: Pruebas de los criterios CR-001 a CR-006 del estándar de API

## Descripción

Agregar las pruebas automáticas que verifican los criterios de cumplimiento `api/CR-001` (todo endpoint salvo `/health` exige token Bearer) y `api/CR-002` (toda respuesta de error usa el formato único con un código del catálogo), recorriendo las rutas registradas para que cubran también los endpoints de historias futuras, y las pruebas de documentación `api/CR-004` (todo endpoint figura en el manual de uso), `api/CR-005` (todo código de `ErrorCode` figura en el manual) y `api/CR-006` (todo endpoint tiene OpenAPI completo: resumen, descripción, modelos de entrada y respuesta y ejemplos), y enlazar esas pruebas como verificación en el estándar.

## Dependencias

- `create_app` y las rutas registradas (TK-004) — se recorren con `app.routes`.
- `ErrorCode` y el registro de errores (TK-003) — catálogo contra el que se compara cada código.
- `TestClient` de FastAPI y pytest — ejecución de las pruebas.
- `docs/standards/api.md` — tabla de criterios con la columna Verificación.

## Referencias

- **Arquitectura:** [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md)
- **Estándares:** [Estándares de API](../../../../standards/api.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── tests/integration/api/
│   ├── + test_cr001_bearer_en_todas_las_rutas.py   # api/CR-001 sobre todas las rutas
│   ├── + test_cr002_formato_error_unico.py         # api/CR-002 sobre el catálogo
│   ├── + test_cr004_endpoints_en_manual.py         # api/CR-004: método y ruta en el manual
│   ├── + test_cr005_errores_en_manual.py           # api/CR-005: códigos de ErrorCode en el manual
│   └── + test_cr006_openapi_completo.py            # api/CR-006: OpenAPI completo por endpoint
└── docs/standards/
    └── ~ api.md                                    # Verificación de CR-001 a CR-006
```

## Plan de implementación

- [x] **IT-01** — Escribir la prueba de `api/CR-001`: cada ruta salvo `/health` responde `401` `TOKEN_MISSING` sin cabecera Bearer.
  Descubrir las rutas desde la aplicación para que un endpoint nuevo quede cubierto sin editar la prueba.
- [x] **IT-02** — Escribir la prueba de `api/CR-002`: provocar cada código del catálogo y comprobar la forma `{"error": {"code", "message"}}` con mensaje en español.
  Incluir `404`, `405`, `422` y `500`.
- [x] **IT-03** — Marcar las pruebas como integración y verificar que no accedan a internet.
- [x] **IT-04** — Actualizar la columna Verificación de `api/CR-001` y `api/CR-002` en `docs/standards/api.md` con los enlaces a las pruebas.
- [x] **IT-05** — Escribir la prueba de `api/CR-004`: cada ruta registrada (método y ruta) aparece en `docs/manual-api/README.md`.
  Descubrir las rutas desde la aplicación y leer el manual con UTF-8.
- [x] **IT-06** — Escribir la prueba de `api/CR-005`: cada valor de `ErrorCode` aparece en el manual.
- [x] **IT-07** — Escribir la prueba de `api/CR-006`: en `/openapi.json` cada operación tiene `summary`, `description`, cuerpo de entrada y respuestas con modelo y ejemplo.
- [x] **IT-08** — Actualizar la columna Verificación de `api/CR-004` a `api/CR-006` en `docs/standards/api.md` con los enlaces a las pruebas.
