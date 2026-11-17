---
id: TK-002
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-002: Selección de claves por modo de descarga y reanudación

## Descripción

Decidir qué claves se consultan según el modo (`PENDING`: nuevas y `FALTANTE`; `FAILED_ONLY`: `FALTANTE` y `NO_AUTORIZADO`; `ALL`: todas las válidas), sin consultar nunca las `INVÁLIDA` ni duplicar comprobantes al reanudar con otro rango, expresado como una tabla de reglas por modo.

## Dependencias

- Estado de claves por cliente (TK-001) — qué ya está resuelto.
- `DownloadMode` (dominio) — modos existentes.

## Referencias

- **Arquitectura:** [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/domain/
│   └── + key_selection.py                     # reglas por modo
└── tests/unit/
    └── + test_key_selection.py                # tres modos, reanudación, inválidas
```

## Plan de implementación

- [x] **IT-01** — Definir una regla por modo en una tabla, sin cadenas `if/elif`.
- [x] **IT-02** — Excluir siempre las claves `INVÁLIDA` y evitar duplicados al reanudar.
- [x] **IT-03** — Escribir pruebas unitarias con claves en distintos estados para los tres modos.

## Observaciones

- Dependencia: TK-001 de esta historia.
