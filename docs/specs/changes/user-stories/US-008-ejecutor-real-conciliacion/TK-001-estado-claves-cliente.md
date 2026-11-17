---
id: TK-001
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-001: Estado de claves por cliente

## Descripción

Ampliar el almacén de estados de claves para que guarde el estado final de cada clave de un cliente (no solo las de un trabajo), de modo que una nueva ejecución del mismo cliente sepa qué ya está descargado. Mientras no exista la base local, la implementación es en memoria.

## Dependencias

- `KeyStateRepository` e `InMemoryKeyStateRepository` (US-003) — se amplían.
- `NotDownloadedKey` y `KeyFinalStatus` (dominio) — estados existentes.
- Reglas BR-02 y de estados finales del SRS-001.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Contrato:** [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/enums/
│   │   └── ~ key_final_status_enum.py         # estado descargado y estados finales
│   ├── application/ports/
│   │   └── ~ key_state_repository.py          # consulta y registro por cliente
│   └── infrastructure/memory/
│       └── ~ in_memory_key_state_repository.py
└── tests/unit/
    └── ~ test_in_memory_key_state_repository.py
```

## Plan de implementación

- [ ] **IT-01** — Agregar al dominio el estado `DOWNLOADED` y mantener los estados finales existentes.
- [ ] **IT-02** — Ampliar el puerto con registrar y consultar el estado de una clave por cliente, sin duplicar claves (BR-02).
  Mantener la compatibilidad con el reintento de US-003.
- [ ] **IT-03** — Ajustar la implementación en memoria y sus pruebas.

## Observaciones

- La persistencia real llega con la base local (US-009).
