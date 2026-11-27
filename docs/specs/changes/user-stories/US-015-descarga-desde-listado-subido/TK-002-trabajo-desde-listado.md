---
id: TK-002
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-002: Trabajo LISTING sin portal

## Descripción

Agregar el tipo de trabajo `LISTING` al dominio: un trabajo que no usa el portal, no pide captcha ni lleva la clave del SRI, y que trae las claves ya leídas del listado subido. El ejecutor lo atiende llamando a `DownloadFromListing` sin abrir la sesión del portal. El estado, la consulta y la cancelación siguen siendo los de cualquier trabajo.

## Dependencias

- `DownloadFromListing` (TK-001) — servicio que descarga y concilia las claves del trabajo.
- `DownloadJob` y `JobKind` ([`download_job.py`](../../../../../src/sri_descargas/domain/download_job.py)) — entidad y tipos de trabajo.
- `RealJobRunner` y `SimulatedJobRunner` — ejecutores que deben reconocer el tipo nuevo.
- `ListedKey` y `NotDownloadedKey` — claves válidas e inválidas que viajan con el trabajo.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Contrato:** [MD-002: Trabajo de descarga](../../../../architecture/api-descargas/models/MD-002-trabajo-descarga.md) · [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   ├── ~ enums/job_kind_enum.py            # valor LISTING
│   │   └── ~ download_job.py                   # claves del listado; sin captcha ni errores de portal
│   └── infrastructure/
│       ├── ~ real_job_runner.py                # LISTING sin sesión del portal
│       └── simulation/~ simulated_job_runner.py # reconoce el tipo nuevo
└── tests/unit/
    ├── ~ test_download_job.py                  # transiciones y reglas del tipo nuevo
    └── ~ test_real_job_runner.py               # trabajo LISTING sin abrir el portal
```

## Plan de implementación

- [ ] **IT-01** — Añadir `LISTING` a `JobKind` y actualizar su docstring.
- [ ] **IT-02** — Agregar a `DownloadJob` las claves válidas e inválidas del listado, vacías en los demás tipos.
- [ ] **IT-03** — Reemplazar las comprobaciones `kind is RETRY` de captcha y errores de portal por un conjunto de tipos que no usan el portal (`RETRY` y `LISTING`), sin cadenas de `if` por tipo.
- [ ] **IT-04** — Hacer que `RealJobRunner` atienda `LISTING` llamando a `DownloadFromListing` sin abrir la sesión y sin exigir la clave del SRI.
- [ ] **IT-05** — Hacer que `SimulatedJobRunner` trate `LISTING` como un trabajo sin pasos de portal.
- [ ] **IT-06** — Escribir pruebas unitarias de la entidad y del ejecutor con dobles; comprobar que la sesión del portal nunca se abre.

## Observaciones

Sin pendientes documentados.
