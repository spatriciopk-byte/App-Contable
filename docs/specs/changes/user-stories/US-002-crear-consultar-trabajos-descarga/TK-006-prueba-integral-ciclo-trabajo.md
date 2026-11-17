---
id: TK-006
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-006: Prueba de punta a punta del ciclo de vida del trabajo

## Descripción

Agregar la prueba integral que recorre un trabajo completo a través de la API con el ejecutor simulado: creación, consulta de avance con tiempo estimado, rechazo de un segundo trabajo con su avance, finalización con resumen y resultado, un trabajo fallido con su error, y comprobación de que la clave del SRI no aparece en respuestas ni logs.

## Dependencias

- Endpoints `POST` y `GET /v1/downloads` y `SimulatedJobRunner` (TK-005) — flujo completo.
- `TestClient` de FastAPI y pytest — ejecución sin red.
- `caplog` de pytest — verificación de que no se filtran secretos.

## Referencias

- **Arquitectura:** [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md) · [DG-001: Estados del trabajo](../../../../architecture/api-descargas/diagrams/DG-001-estados-trabajo.md) · [MD-002: Trabajo de descarga](../../../../architecture/api-descargas/models/MD-002-trabajo-descarga.md)
- **Estándares:** [Estándares de pruebas](../../../../standards/testing.md) · [Estándares de API](../../../../standards/api.md) · [Estándares de seguridad](../../../../standards/security.md)

## Archivos afectados

```text
App-Contable/
└── tests/integration/api/
    ├── + test_ciclo_vida_trabajo.py          # QUEUED→RUNNING→COMPLETED y FAILED
    └── + test_clave_no_se_filtra.py          # clave del SRI ausente en respuestas y logs
```

## Plan de implementación

- [x] **IT-01** — Escribir la prueba del ciclo completo hasta `COMPLETED` con `outcome` y resumen.
  Cubrir `COMPLETED_WITH_MISSING` con un ejecutor que deja claves faltantes.
- [x] **IT-02** — Escribir la prueba de un trabajo `FAILED` con `error.code` y mensaje en español.
- [x] **IT-03** — Escribir la prueba del `409 JOB_IN_PROGRESS` con el avance del trabajo activo.
- [x] **IT-04** — Escribir la prueba de que la clave del SRI no aparece en ninguna respuesta ni log.
  Buscar la clave de prueba en las respuestas y en `caplog`.
