---
id: TK-005
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-005: Cancelación y errores de ejecución con cierre de recursos

## Descripción

Garantizar que ante una cancelación, la parada del servidor o un error de escritura el ejecutor conserve en `DESCARGADO` las claves ya bajadas, cierre el navegador y termine el trabajo como `CANCELLED` o como `FAILED` con `STORAGE_ERROR`.

## Dependencias

- `RealJobRunner` (TK-003) — dónde se detiene.
- `PortalSession` (US-005) — cierre del navegador.
- `ErrorCode.STORAGE_ERROR` — error de escritura.
- `CancelDownloadJob` y `BackgroundJobExecutor` (US-003) — cancelación y parada.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-006: API HTTP local](../../../../adr/ADR-006-api-http-local-fastapi.md)
- **Contrato:** [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/infrastructure/
│   └── ~ real_job_runner.py                   # cierre de recursos y STORAGE_ERROR
└── tests/unit/
    └── + test_real_job_runner_shutdown.py     # cancelación, error de disco
```

## Plan de implementación

- [x] **IT-01** — Cerrar la sesión y el navegador en todos los caminos de salida del ejecutor.
- [x] **IT-02** — Conservar el estado de las claves ya descargadas ante cancelación o parada.
- [x] **IT-03** — Convertir un error de escritura en `FAILED` con `STORAGE_ERROR` y mensaje en español.
- [x] **IT-04** — Escribir pruebas unitarias de cancelación, parada y error de disco.

## Observaciones

- Dependencia: TK-003 de esta historia.
