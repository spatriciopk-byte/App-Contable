---
id: TK-001
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-001: Servicio compartido DownloadFromListing

## Descripción

Extraer de `RealJobRunner` el tramo posterior al listado (selección de claves por modo, descarga con el web service, estado por clave, avance y conciliación) a un caso de uso `DownloadFromListing` que recibe las claves ya leídas y las entrega al descargador. `RealJobRunner` lo llama tras obtener los listados del portal, con el mismo comportamiento observable de hoy. Queda listo para que el trabajo desde un listado subido lo use sin abrir el portal.

## Dependencias

- `RealJobRunner` ([`real_job_runner.py`](../../../../../src/sri_descargas/infrastructure/real_job_runner.py)) — origen de `_download_keys`, `_save_result` y `_summarize`.
- `DownloadVoucherXml` y `KeyResult` (US-007) — descarga por clave.
- `select_keys` y `reconcile` (US-008) — selección por modo y conciliación.
- `KeyStateRepository`, `OutputLayout`, `ProgressReporter`, `CancelSignal` y `StepRecorder` — estado, carpetas, avance, cancelación y bitácora.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Contrato:** [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── application/use_cases/
│   │   └── + download_from_listing.py          # DownloadFromListing: selección, descarga, estado y resumen
│   └── infrastructure/
│       ├── ~ real_job_runner.py                # delega en DownloadFromListing tras el listado
│       └── ~ real_runner_factory.py            # compone el servicio y lo inyecta
└── tests/unit/
    ├── + test_download_from_listing.py         # servicio con dobles
    └── ~ test_real_job_runner.py               # sigue verde sin cambiar su comportamiento
```

## Plan de implementación

- [x] **IT-01** — Crear `DownloadFromListing` en `application/use_cases/` con las piezas inyectadas por puerto.
  Recibe trabajo, claves válidas, claves inválidas, reportero, señal de cancelación y registro de pasos, y devuelve el `JobSummary`. Sin ramas por tipo de comprobante.
- [x] **IT-02** — Mover al servicio la selección con `select_keys`, la descarga con avance por clave y el guardado del estado y detalle de cada clave.
- [x] **IT-03** — Mover al servicio la conciliación y el resumen, incluido el caso de trabajo cancelado o fallido (`complete` falso) y los pasos de bitácora.
- [x] **IT-04** — Hacer que `RealJobRunner` conserve solo la sesión del portal y los listados, y llame al servicio con las claves obtenidas; el reintento (`RETRY`) usa la misma llamada.
- [x] **IT-05** — Componer el servicio en `real_runner_factory.py` y revisar que la capa de aplicación no importe de `infrastructure` (import-linter).
- [x] **IT-06** — Escribir pruebas unitarias del servicio y comprobar que las de `RealJobRunner` pasan sin cambios.

## Observaciones

Sin pendientes documentados.
