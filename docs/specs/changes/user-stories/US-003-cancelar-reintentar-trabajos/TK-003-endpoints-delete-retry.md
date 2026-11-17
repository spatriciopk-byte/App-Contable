---
id: TK-003
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-003: Endpoints DELETE y POST retry de trabajos de descarga

## Descripción

Exponer `DELETE /v1/downloads/{job_id}` y `POST /v1/downloads/{job_id}/retry` sobre los casos de uso `CancelDownloadJob` y `RetryMissingKeys`, con los códigos y respuestas del contrato (`200`, `202` con `Location` y rango efectivo, `404`, `409`), y las pruebas de integración correspondientes.

## Dependencias

- `CancelDownloadJob` (TK-001) y `RetryMissingKeys` (TK-002) — lógica de los endpoints.
- Router y esquemas de `/v1/downloads` (US-002 TK-005) — se extienden.
- `ApiError` y manejadores (US-001 TK-003) — `404` y `409`.

## Referencias

- **Arquitectura:** [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [API-001: cancelar trabajo](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#delete-downloads-job-id) · [API-001: reintentar claves faltantes](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#post-downloads-job-id-retry) · [MD-002: Trabajo de descarga](../../../../architecture/api-descargas/models/MD-002-trabajo-descarga.md) · [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md)
- **Estándares:** [ADR-009: Documentación de la API](../../../../adr/ADR-009-documentacion-de-la-api.md) · [Manual de la API](../../../../manual-api/README.md) · [Estándares de API](../../../../standards/api.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/interfaces/api/routers/
│   └── ~ downloads.py                        # DELETE y POST retry
└── tests/integration/api/
    ├── + test_cancelar_trabajo.py            # 200, 409 y 404
    └── + test_reintentar_trabajo.py          # 202, 409 JOB_NOT_RETRYABLE y JOB_IN_PROGRESS
├── ~ docs/manual-api/README.md              # manual de uso y estado de disponibilidad
```

## Plan de implementación

- [x] **IT-01** — Implementar `DELETE /v1/downloads/{job_id}` con `200` cuando el trabajo ya se detuvo, `409 JOB_ALREADY_FINISHED` y `404 JOB_NOT_FOUND`.
- [x] **IT-02** — Implementar `POST /v1/downloads/{job_id}/retry` con `202`, `Location` y rango efectivo, y los `409` y `404` del contrato.
  El `409 JOB_IN_PROGRESS` incluye `details.active_job`.
- [x] **IT-03** — Escribir pruebas de integración con `TestClient` y un ejecutor simulado que deja claves faltantes.
- [x] **IT-04** — Comprobar que ambos endpoints exigen token Bearer (cubierto por la prueba de `api/CR-001`).
- [x] **IT-05** — Documentar `DELETE` y `POST .../retry` en OpenAPI y en el manual (secciones 6.4 y 6.5); marcarlos como `Disponible`.
  Incluir los errores `JOB_ALREADY_FINISHED`, `JOB_NOT_RETRYABLE` y `JOB_IN_PROGRESS` con su explicación.
