---
id: TK-002
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-002: Escritura mensual .log y .jsonl, retención y evento de fin

## Descripción

Implementar `AuditLog` escribiendo cada evento en la carpeta del mes (`logs\AAAA-MM\`) en `bitacora_AAAA-MM.log` (texto) y `bitacora_AAAA-MM.jsonl` (JSON Lines UTF-8) con el mismo contenido, eliminar al iniciar los meses con más de 12 meses de antigüedad y garantizar el evento de fin, también ante una cancelación o la parada del servidor. Se conecta al ciclo de vida de los trabajos para reemplazar el log provisional `INTERRUMPIDO` de US-003.

## Dependencias

- `AuditLog` y `AuditEvent` (TK-001) — contrato que se implementa.
- `AppSettings.logs_dir` — carpeta de logs configurada al arrancar.
- `RunDownloadJob` y `BackgroundJobExecutor` (US-002 y US-003) — puntos donde empieza y termina cada ejecución.
- `Clock` (puerto) — mes y hora del evento.

## Referencias

- **Arquitectura:** [ADR-005: Bitácora mensual](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Estándares:** [Estándares de observabilidad](../../../../standards/observability.md) · [Estándares de seguridad](../../../../standards/security.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── application/use_cases/
│   │   └── ~ run_download_job.py              # inicio y fin de cada ejecución
│   ├── infrastructure/
│   │   ├── ~ background_job_executor.py       # fin INTERRUMPIDO al detener el servidor
│   │   └── logging/
│   │       └── + monthly_audit_log.py         # escritura .log/.jsonl, retención y fin
│   └── interfaces/api/
│       └── ~ app.py                           # inyecta la bitácora con settings.logs_dir
└── tests/unit/
    ├── + test_monthly_audit_log.py            # formatos, mes, retención de 12 meses
    └── ~ test_parada_servidor.py              # fin INTERRUMPIDO en la bitácora
```

## Plan de implementación

- [ ] **IT-01** — Implementar `MonthlyAuditLog`: una línea de texto y un objeto JSON por evento, en la carpeta del mes del evento.
  Formato de línea y campos según el estándar de observabilidad.
- [ ] **IT-02** — Eliminar al iniciar las carpetas de meses con más de 12 meses, con su bitácora y capturas.
- [ ] **IT-03** — Registrar siempre el evento de fin con el resultado y el último paso alcanzado, incluso ante una excepción, cancelación o parada del servidor.
  El resultado `INTERRUMPIDO` reemplaza el log provisional de `BackgroundJobExecutor.shutdown`.
- [ ] **IT-04** — Conectar `RunDownloadJob` y la fábrica de la aplicación a la bitácora con la carpeta `logs_dir`.
  La clave del SRI y el token no pasan por la bitácora.
- [ ] **IT-05** — Escribir pruebas unitarias con `tmp_path` del formato, el mes, la retención y el evento de fin.

## Observaciones

- Dependencia: TK-001 de esta historia.
