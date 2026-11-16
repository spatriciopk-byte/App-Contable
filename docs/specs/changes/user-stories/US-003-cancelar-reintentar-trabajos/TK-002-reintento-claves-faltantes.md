---
id: TK-002
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-002: Caso de uso de reintento de claves FALTANTE

## Descripción

Implementar `RetryMissingKeys`: sobre un trabajo terminado con claves en `FALTANTE` crea un trabajo nuevo (`kind = RETRY`) que consulta solo esas claves, sin iniciar sesión en el portal ni requerir ni guardar la clave del SRI. Define el puerto de estado de claves y su implementación en memoria, y rechaza el reintento sin faltantes (`JOB_NOT_RETRYABLE`), con otro trabajo en curso (`JOB_IN_PROGRESS`) o con trabajo desconocido (`JOB_NOT_FOUND`).

## Dependencias

- `DownloadJob`, `JobRepository`, `JobRunner` y `CreateDownloadJob` (US-002 TK-001 y TK-004) — se reutiliza la creación de trabajos.
- Puerto `KeyStateRepository` — consulta de claves por estado final de cada trabajo.
- Modo de descarga `FAILED_ONLY` y regla de claves `FALTANTE` — alcance de la consulta.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [API-001: reintentar claves faltantes](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#post-downloads-job-id-retry) · [MD-002: Trabajo de descarga](../../../../architecture/api-descargas/models/MD-002-trabajo-descarga.md) · [MD-005: Clave no descargada](../../../../architecture/api-descargas/models/MD-005-clave-no-descargada.md) · [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de API](../../../../standards/api.md) · [Estándares de seguridad](../../../../standards/security.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── application/
│   │   ├── ports/
│   │   │   └── + key_state_repository.py     # puerto KeyStateRepository
│   │   └── use_cases/
│   │       └── + retry_missing_keys.py       # RetryMissingKeys
│   └── infrastructure/memory/
│       └── + in_memory_key_state_repository.py  # estado de claves en memoria
└── tests/unit/
    └── + test_retry_missing_keys.py          # solo FALTANTE, sin clave del SRI, rechazos
```

## Plan de implementación

- [ ] **IT-01** — Definir el puerto `KeyStateRepository` con la consulta de claves `FALTANTE` de un trabajo.
  La persistencia real llegará con las historias de descarga; aquí basta la implementación en memoria.
- [ ] **IT-02** — Implementar `RetryMissingKeys` reutilizando la creación de trabajos de `CreateDownloadJob`.
  El trabajo nuevo lleva `kind = RETRY`, `retry_of` y las claves a consultar; no reabre el original.
- [ ] **IT-03** — Garantizar que el reintento no pide ni almacena la clave del SRI ni abre el portal.
- [ ] **IT-04** — Rechazar el reintento sin faltantes, con otro trabajo activo o con un trabajo desconocido.
  `JOB_NOT_RETRYABLE`, `JOB_IN_PROGRESS` (con avance) y `JOB_NOT_FOUND`.
- [ ] **IT-05** — Escribir pruebas unitarias: solo se consultan claves `FALTANTE` (0 consultas para `DESCARGADO`, `NO_AUTORIZADO` o `INVÁLIDA`).
