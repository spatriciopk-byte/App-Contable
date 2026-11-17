---
id: TK-004
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-004: Caso de uso FetchVoucherListings: recorrido del período y listado original

## Descripción

Recorrer el período mes a mes y día a día sin pasar del día actual, pedir el listado de cada mes y tipo al puerto `ListingFetcher`, conservar el `.txt` tal como llegó en `listados\` del mes y devolver las claves registradas; un mes o tipo sin comprobantes se registra con 0 y no es un error.

## Dependencias

- `ListingFetcher` y registro de tipos (TK-001) — obtención del listado.
- Lectura del listado (TK-003) — claves y estados.
- `OutputLayout` (ADR-008) — carpeta `listados\`.
- `Clock` — fecha de hoy para no pasar del día actual.

## Referencias

- **Arquitectura:** [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) · [ADR-008: Carpetas de salida](../../../../adr/ADR-008-estructura-carpetas-salida.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md)
- **Laboratorio:** [LAB-002: Portal SRI en Línea](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/application/use_cases/
│   └── + fetch_voucher_listings.py            # FetchVoucherListings
└── tests/unit/
    └── + test_fetch_voucher_listings.py       # recorrido, listado original, 0 comprobantes
```

## Plan de implementación

- [x] **IT-01** — Calcular el recorrido de meses y días del período efectivo, sin pasar de hoy.
- [x] **IT-02** — Pedir cada listado por mes y tipo y conservarlo sin modificar en `listados\`.
- [x] **IT-03** — Registrar 0 comprobantes para meses y tipos vacíos sin tratarlo como error.
- [x] **IT-04** — Devolver las claves con su estado y mes de emisión.
- [x] **IT-05** — Escribir pruebas unitarias con un `ListingFetcher` simulado.

## Observaciones

- Dependencia: TK-001 y TK-003 de esta historia.
