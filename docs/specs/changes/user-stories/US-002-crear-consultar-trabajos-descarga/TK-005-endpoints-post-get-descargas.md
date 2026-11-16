---
id: TK-005
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-005: Endpoints POST y GET /v1/downloads con ejecutor simulado

## Descripción

Exponer `POST /v1/downloads` (`202` con `job_id`, cabecera `Location` y rango efectivo) y `GET /v1/downloads/{job_id}` sobre los casos de uso, con los esquemas de solicitud y respuesta del contrato, la traducción de errores del dominio a `422`, `409` y `404`, y un `SimulatedJobRunner` que recorre los estados con progreso para poder probar la API desde Postman mientras no exista la descarga real.

## Dependencias

- `CreateDownloadJob` y `GetDownloadJob` (TK-004) — lógica de los endpoints.
- `create_app` y la dependencia Bearer (US-001 TK-004) — se registra el router nuevo.
- `ApiError` y los manejadores (US-001 TK-003) — `422`, `409` y `404`.
- Esquemas de solicitud y respuesta basados en pydantic (incluido con `fastapi`).

## Referencias

- **Arquitectura:** [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [API-001: crear trabajo](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#post-downloads) · [API-001: consultar trabajo](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#get-downloads-job-id) · [MD-001: Solicitud de descarga](../../../../architecture/api-descargas/models/MD-001-solicitud-descarga.md) · [MD-002: Trabajo de descarga](../../../../architecture/api-descargas/models/MD-002-trabajo-descarga.md) · [MD-003: Progreso del trabajo](../../../../architecture/api-descargas/models/MD-003-progreso-trabajo.md) · [MD-004: Resumen del trabajo](../../../../architecture/api-descargas/models/MD-004-resumen-trabajo.md) · [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md)
- **Estándares:** [ADR-009: Documentación de la API](../../../../adr/ADR-009-documentacion-de-la-api.md) · [Manual de la API](../../../../manual-api/README.md) · [Estándares de API](../../../../standards/api.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de seguridad](../../../../standards/security.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── infrastructure/simulation/
│   │   ├── + __init__.py                     # resumen del paquete
│   │   └── + simulated_job_runner.py         # recorre estados y progreso de prueba
│   └── interfaces/api/
│       ├── ~ app.py                          # registra el router de descargas
│       ├── schemas/
│       │   ├── + __init__.py                 # resumen del paquete
│       │   └── + downloads.py                # solicitud y respuestas MD-001 a MD-004
│       └── routers/
│           └── + downloads.py                # POST y GET /v1/downloads
└── tests/integration/api/
    ├── + test_crear_trabajo.py               # 202, 422 y 409 con avance
    └── + test_consultar_trabajo.py           # progreso, estados y 404
├── ~ docs/manual-api/README.md              # manual de uso y estado de disponibilidad
```

## Plan de implementación

- [ ] **IT-01** — Definir los esquemas de la solicitud (campos de MD-001) y de la respuesta del trabajo (MD-002 a MD-004).
  No incluir nunca `identification` completa, `sri_password` ni el token en una respuesta.
- [ ] **IT-02** — Implementar `POST /v1/downloads`: `202` con `job_id`, `status` `QUEUED`, rango efectivo y cabecera `Location`.
  Rechazar campos desconocidos con `422`, incluido `output_dir`.
- [ ] **IT-03** — Traducir `InvalidDownloadRequestError` a `422 INVALID_PARAMETERS` y el trabajo activo a `409 JOB_IN_PROGRESS` con `details.active_job`.
- [ ] **IT-04** — Implementar `GET /v1/downloads/{job_id}` con el progreso completo y `404 JOB_NOT_FOUND`.
- [ ] **IT-05** — Implementar `SimulatedJobRunner` y usarlo como ejecutor por defecto mientras no exista la descarga real.
  El ejecutor real se conectará por el puerto `JobRunner` sin modificar los endpoints.
- [ ] **IT-06** — Escribir pruebas de integración con `TestClient` de cada respuesta y de los códigos de error.
  Usar solicitudes con identificaciones sintéticas.
- [ ] **IT-07** — Documentar `POST` y `GET /v1/downloads` en OpenAPI (resumen, descripción, modelos de entrada y respuesta, ejemplos y errores) y en el manual (secciones 6.2, 6.3, 7 y 8); marcarlos como `Disponible`.
  Incluir los ejemplos de `202`, `422` y `409` con el avance del trabajo activo, probados en las pruebas de integración.
