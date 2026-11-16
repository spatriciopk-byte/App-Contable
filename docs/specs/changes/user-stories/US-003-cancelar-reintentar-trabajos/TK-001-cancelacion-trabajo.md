---
id: TK-001
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-001: Cancelación cooperativa de trabajos y parada del servidor

## Descripción

Agregar la cancelación del trabajo: señal de cancelación en el puerto `JobRunner`, caso de uso `CancelDownloadJob` que deja el trabajo en `CANCELLED` conservando las claves ya procesadas y liberando recursos, rechazo sobre un trabajo ya terminado (`JOB_ALREADY_FINISHED`) o desconocido (`JOB_NOT_FOUND`), e interrupción ordenada del trabajo activo al detener el servidor.

## Dependencias

- Puerto `JobRunner`, `DownloadJob` y `JobRepository` (US-002 TK-001) — se extienden con la señal.
- Ejecutor en segundo plano (US-002 TK-004) — espera a que el runner atienda la cancelación.
- `threading.Event` — señal de cancelación cooperativa.
- Evento de ciclo de vida de la aplicación FastAPI — parada del servidor.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [API-001: cancelar trabajo](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#delete-downloads-job-id) · [MD-002: Trabajo de descarga](../../../../architecture/api-descargas/models/MD-002-trabajo-descarga.md) · [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md) · [DG-001: Estados del trabajo](../../../../architecture/api-descargas/diagrams/DG-001-estados-trabajo.md) · [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de API](../../../../standards/api.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── application/
│   │   ├── ports/
│   │   │   └── ~ job_runner.py               # señal de cancelación en el puerto
│   │   └── use_cases/
│   │       └── + cancel_download_job.py      # CancelDownloadJob
│   ├── infrastructure/
│   │   ├── ~ background_job_executor.py      # propaga la cancelación al runner
│   │   └── simulation/
│   │       └── ~ simulated_job_runner.py     # atiende la cancelación
│   └── interfaces/api/
│       └── ~ app.py                          # interrupción al detener el servidor
└── tests/unit/
    ├── + test_cancel_download_job.py         # CANCELLED, ya terminado y desconocido
    └── + test_parada_servidor.py             # trabajo activo interrumpido
```

## Plan de implementación

- [ ] **IT-01** — Agregar la señal de cancelación al contrato del puerto `JobRunner`.
  Los runners existentes y futuros la consultan entre unidades de trabajo.
- [ ] **IT-02** — Implementar `CancelDownloadJob`: trabajo activo → `CANCELLED`; terminado → `JOB_ALREADY_FINISHED`; desconocido → `JOB_NOT_FOUND`.
  Conservar el estado de las claves ya procesadas y liberar recursos como el navegador.
- [ ] **IT-03** — Hacer que el ejecutor en segundo plano espere a que el runner se detenga antes de dar el trabajo por cancelado.
- [ ] **IT-04** — Interrumpir el trabajo activo al detener el servidor, registrando el fin como interrumpido.
  Se mapea a `CANCELLED` en la API y a `INTERRUMPIDO` en la bitácora.
- [ ] **IT-05** — Escribir pruebas unitarias con un runner simulado que respeta la señal.
