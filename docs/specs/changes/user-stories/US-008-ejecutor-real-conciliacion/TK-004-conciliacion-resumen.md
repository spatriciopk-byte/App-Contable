---
id: TK-004
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-004: Conciliación y resumen final del trabajo

## Descripción

Construir el resumen del trabajo: asignar a cada clave su estado final, calcular totales (descargados, no autorizados, faltantes, inválidas y fuera del rango pedido), reportar los no descargados con su motivo y el mensaje del SRI, y garantizar que los totales cuadren con el total de claves válidas.

## Dependencias

- `JobSummary`, `KeyTotals` y `NotDownloadedKey` (dominio) — estructura del resumen.
- Resultados de `DownloadVoucherXml` (US-007) — estado de cada clave.
- Regla del mes de emisión (BR-04) — conteo «fuera del rango pedido».

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Contrato:** [MD-004: Resumen del trabajo](../../../../architecture/api-descargas/models/MD-004-resumen-trabajo.md) · [MD-005: Clave no descargada](../../../../architecture/api-descargas/models/MD-005-clave-no-descargada.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/domain/
│   └── + reconciliation.py                    # totales e invariante
└── tests/unit/
    └── + test_reconciliation.py               # cuadre de totales, fuera de rango
```

## Plan de implementación

- [x] **IT-01** — Calcular los totales por estado y las claves fuera del rango pedido.
- [x] **IT-02** — Construir la lista de no descargados con motivo y mensaje del SRI.
- [x] **IT-03** — Verificar que descargados + no autorizados + faltantes igualen las claves válidas.
- [x] **IT-04** — Escribir pruebas unitarias del cuadre y de claves emitidas fuera del rango.

## Observaciones

- Las rutas de salida del resumen se completan cuando existan Excel y PDF (US-009 y US-010).
