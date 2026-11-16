---
id: TK-004
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-004: Casos de uso crear y consultar trabajo de descarga

## Descripción

Implementar los casos de uso `CreateDownloadJob` (valida la solicitud, rechaza si hay un trabajo activo devolviendo su avance, crea el trabajo en `QUEUED` y lo entrega al ejecutor en segundo plano) y `GetDownloadJob` (estado, paso, mes y día en proceso, descargados, total, faltantes, porcentaje, tiempo transcurrido, tiempo estimado restante y rango efectivo). Incluye el cálculo del progreso y de la estimación, y el ejecutor en segundo plano que lanza el `JobRunner`.

## Dependencias

- `DownloadJob`, puertos `JobRunner`, `JobRepository` y `Clock` (TK-001) — estado y ejecución.
- `DownloadRequest` validada (TK-002) — entrada del caso de uso crear.
- Carpetas configuradas y `OutputLayout` (TK-003) — destino que recibe el ejecutor.
- `threading` — ejecutor en segundo plano, seguro entre hilos.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [MD-002: Trabajo de descarga](../../../../architecture/api-descargas/models/MD-002-trabajo-descarga.md) · [MD-003: Progreso del trabajo](../../../../architecture/api-descargas/models/MD-003-progreso-trabajo.md) · [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md) · [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md) · [DG-001: Estados del trabajo](../../../../architecture/api-descargas/diagrams/DG-001-estados-trabajo.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de API](../../../../standards/api.md) · [Estándares de seguridad](../../../../standards/security.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   └── + progress_estimator.py           # porcentaje, faltantes y tiempo estimado (desde 5 claves)
│   ├── application/use_cases/
│   │   ├── + create_download_job.py          # CreateDownloadJob
│   │   └── + get_download_job.py             # GetDownloadJob
│   └── infrastructure/
│       └── + background_job_executor.py      # lanza el JobRunner en un hilo
└── tests/unit/
    ├── + test_progress_estimator.py          # cálculo y casos sin estimación
    ├── + test_create_download_job.py         # QUEUED, rechazo y 409 con avance
    └── + test_get_download_job.py            # progreso, 404 y estados finales
```

## Plan de implementación

- [ ] **IT-01** — Implementar el cálculo de `remaining`, `percentage`, `elapsed_seconds` y `estimated_remaining_seconds`.
  La estimación es `null` hasta tener 5 claves procesadas o fuera de `DOWNLOADING_XML`; 0 en `FINISHED`. Ver MD-003.
- [ ] **IT-02** — Implementar `CreateDownloadJob`: validar, comprobar el trabajo activo y registrar el trabajo en `QUEUED`.
  Si hay uno activo, devolver su avance para el `409` (`details.active_job`) con la identificación parcialmente oculta.
- [ ] **IT-03** — Implementar el ejecutor en segundo plano que pasa el trabajo a `RUNNING` y lo entrega al `JobRunner`.
  Un error inesperado del runner deja el trabajo en `FAILED` con `INTERNAL_ERROR`.
- [ ] **IT-04** — Implementar `GetDownloadJob` con el progreso completo y `JOB_NOT_FOUND` para un identificador desconocido.
- [ ] **IT-05** — Al llegar a un estado final, calcular el resultado (`COMPLETED` con `outcome`, `FAILED` con `error`) y descartar la clave del SRI.
  La clave nunca sale en respuestas, logs ni bitácora.
- [ ] **IT-06** — Escribir pruebas unitarias con un `JobRunner` y un `Clock` simulados.
  Cubrir un solo trabajo activo, el `409` informativo y la estimación.
