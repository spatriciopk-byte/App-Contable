---
id: TK-001
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-001: Dominio del trabajo de descarga, puerto JobRunner y registro en memoria

## Descripción

Modelar en el dominio el trabajo de descarga (estados, resultado, progreso, resumen y error) con sus transiciones válidas, definir el puerto `JobRunner` que ejecuta el trabajo y el puerto de repositorio de trabajos con su implementación en memoria, que garantiza un solo trabajo activo a la vez. Se incluye un reloj inyectable para fijar la fecha de hoy y medir tiempos.

## Dependencias

- `enum.StrEnum` y `dataclasses` de la biblioteca estándar — el dominio no importa librerías de terceros.
- Capa `application/ports/` — puertos `JobRunner`, `JobRepository` y `Clock`.
- Capa `infrastructure/` — repositorio en memoria y reloj del sistema.
- `threading.Lock` — exclusión del trabajo activo en el repositorio en memoria.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [MD-002: Trabajo de descarga](../../../../architecture/api-descargas/models/MD-002-trabajo-descarga.md) · [MD-003: Progreso del trabajo](../../../../architecture/api-descargas/models/MD-003-progreso-trabajo.md) · [MD-004: Resumen del trabajo](../../../../architecture/api-descargas/models/MD-004-resumen-trabajo.md) · [MD-005: Clave no descargada](../../../../architecture/api-descargas/models/MD-005-clave-no-descargada.md) · [DG-001: Estados del trabajo](../../../../architecture/api-descargas/diagrams/DG-001-estados-trabajo.md) · [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de API](../../../../standards/api.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   ├── + download_job.py                 # DownloadJob y transiciones de estado
│   │   └── + job_models.py                   # JobStatus, JobOutcome, JobKind, Progress, JobSummary, JobError
│   ├── application/ports/
│   │   ├── + job_runner.py                   # puerto JobRunner y ProgressReporter
│   │   ├── + job_repository.py               # puerto JobRepository (un trabajo activo)
│   │   └── + clock.py                        # puerto Clock
│   └── infrastructure/
│       ├── memory/
│       │   ├── + __init__.py                 # resumen del paquete
│       │   └── + in_memory_job_repository.py # un solo trabajo activo, seguro entre hilos
│       └── + system_clock.py                 # reloj real con zona horaria local
└── tests/unit/
    ├── + test_download_job.py                # transiciones válidas e inválidas
    └── + test_in_memory_job_repository.py    # un solo trabajo activo
```

## Plan de implementación

- [x] **IT-01** — Definir `JobStatus`, `JobOutcome`, `JobKind`, `Progress`, `JobSummary` y `JobError` según los modelos MD-002 a MD-005.
  `JobOutcome` solo existe en `COMPLETED`; `JobError` solo en `FAILED`.
- [x] **IT-02** — Implementar `DownloadJob` con las transiciones del diagrama de estados y rechazo de las inválidas.
  `COMPLETED`, `FAILED` y `CANCELLED` son finales. La clave del SRI se descarta al llegar a un estado terminal.
- [x] **IT-03** — Definir los puertos `JobRunner`, `ProgressReporter`, `JobRepository` y `Clock`.
  `JobRunner` recibe el trabajo, un reportero de progreso y una señal de cancelación.
- [x] **IT-04** — Implementar `InMemoryJobRepository` con un solo trabajo activo y seguridad entre hilos.
  Registrar un segundo trabajo activo devuelve el activo en lugar de crear otro.
- [x] **IT-05** — Implementar `SystemClock` con la fecha y hora locales del equipo.
- [x] **IT-06** — Escribir pruebas unitarias de transiciones, trabajo único y descarte de la clave.
  Sin acceso a red ni a disco.
