---
id: TK-003
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-003: RealJobRunner: orquestación de sesión, listado y descarga

## Descripción

Implementar el ejecutor real del puerto `JobRunner`: abrir la sesión del portal, obtener los listados de cada mes y tipo, seleccionar las claves según el modo y descargarlas con el descargador genérico, informando el avance y respetando la señal de cancelación entre claves. Reemplaza al ejecutor simulado sin cambiar los endpoints.

## Dependencias

- `PortalSession` (US-005), `FetchVoucherListings` (US-006) y `DownloadVoucherXml` (US-007) — piezas orquestadas.
- Selección por modo (TK-002) y estado de claves (TK-001).
- `JobRunner`, `ProgressReporter` y `CancelSignal` (US-002) — contrato del ejecutor.
- `AuditLog` (US-004) — pasos del bot.

## Referencias

- **Arquitectura:** [ADR-001: Estrategia de obtención](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-006: API HTTP local](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Contrato:** [API-001: trabajos de descarga](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md) · [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/infrastructure/
│   └── + real_job_runner.py                   # RealJobRunner
└── tests/unit/
    └── + test_real_job_runner.py              # orquestación con dobles y cancelación
```

## Plan de implementación

- [x] **IT-01** — Implementar `RealJobRunner` con las piezas inyectadas por puerto, sin ramas por tipo de comprobante.
- [x] **IT-02** — Informar el paso en curso, mes y día, descargados, total y faltantes por el reportero.
- [x] **IT-03** — Consultar la señal de cancelación entre claves y detenerse conservando lo procesado.
- [x] **IT-04** — Descartar la clave del SRI al terminar y registrar cada paso en la bitácora.
- [x] **IT-05** — Escribir pruebas unitarias con dobles de sesión, listado y descargador.

## Observaciones

- Dependencia: US-005, US-006, US-007 y TK-001 y TK-002 de esta historia.
