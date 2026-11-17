---
id: TK-001
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-001: Evento de bitácora y puerto AuditLog

## Descripción

Definir el evento de la bitácora (paso, estado, detalle, captura opcional), el resultado de una ejecución y el puerto `AuditLog` con el que los casos de uso y los adaptadores registran lo que ocurre, sin conocer archivos ni formatos. Los datos sensibles nunca entran al evento: el RUC se muestra parcialmente oculto y la clave del SRI y el token no tienen dónde viajar.

## Dependencias

- `mask_identification` (dominio) — ocultamiento parcial del RUC que ya existe.
- `Clock` (puerto) — fecha y hora de cada evento, para poder fijarla en pruebas.

## Referencias

- **Arquitectura:** [ADR-005: Bitácora mensual](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Estándares:** [Estándares de observabilidad](../../../../standards/observability.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   ├── enums/
│   │   │   ├── + audit_status_enum.py         # INICIO, OK, ERROR, CAPTCHA, FIN
│   │   │   └── + run_result_enum.py           # EXITOSO, FALLIDO, INTERRUMPIDO
│   │   └── + audit_event.py                   # evento inmutable con paso, estado y detalle
│   └── application/ports/
│       └── + audit_log.py                     # puerto AuditLog
└── tests/unit/
    └── + test_audit_event.py                  # RUC oculto, id de ejecución, pasos pNN
```

## Plan de implementación

- [x] **IT-01** — Definir los enums de estado del evento y de resultado de la ejecución.
  Los nombres de los miembros van en inglés; el texto que se escribe en el log (`INICIO`, `OK`, `ERROR`, `CAPTCHA`, `FIN`, `EXITOSO`, `FALLIDO`, `INTERRUMPIDO`) es la etiqueta en español del estándar.
- [x] **IT-02** — Crear `AuditEvent` inmutable con fecha, id de ejecución de 8 hexadecimales, RUC parcialmente oculto, paso `pNN` con nombre, estado, detalle y ruta de captura opcional.
- [x] **IT-03** — Definir el puerto `AuditLog` con iniciar ejecución, registrar evento y finalizar ejecución con su resultado y el último paso alcanzado.
- [x] **IT-04** — Escribir pruebas unitarias del evento: ocultamiento del RUC, formato del id, numeración de pasos y ausencia de la clave del SRI.

## Observaciones

- Las capturas y la escritura a archivos son de las TK siguientes de esta historia.
