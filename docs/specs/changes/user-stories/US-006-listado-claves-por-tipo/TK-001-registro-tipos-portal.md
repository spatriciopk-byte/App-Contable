---
id: TK-001
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-001: Registro de tipos del portal y puerto ListingFetcher

## Descripción

Definir el puerto `ListingFetcher` parametrizado por `VoucherType` y el registro de tipos habilitados que traduce cada tipo al valor de su selector en el portal (`1` factura, `2` liquidación de compra, `3` nota de crédito, `4` nota de débito, `6` retención). Solo `01` queda habilitado; solicitar un tipo no habilitado se rechaza con un error claro, sin abrir el portal.

## Dependencias

- `VoucherType` (dominio) — códigos del SRI.
- `portal_selectors` (US-005 TK-002) — hogar de los valores del selector del portal.
- `AppSettings` o configuración del registro — tipos habilitados.

## Referencias

- **Arquitectura:** [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md)
- **Laboratorio:** [LAB-002: Portal SRI en Línea](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   └── + voucher_type_errors.py           # tipo no habilitado
│   ├── application/ports/
│   │   └── + listing_fetcher.py               # puerto ListingFetcher(VoucherType)
│   └── infrastructure/sri_portal/
│       └── + portal_voucher_types.py          # código del portal ↔ VoucherType, habilitados
└── tests/unit/
    └── + test_portal_voucher_types.py         # mapeo, solo 01 habilitado, rechazo
```

## Plan de implementación

- [x] **IT-01** — Definir el puerto `ListingFetcher` que recibe `VoucherType`, año, mes y día y devuelve el listado.
- [x] **IT-02** — Crear el registro de tipos con el mapeo código del portal ↔ `VoucherType` y la lista de habilitados.
  Agregar un tipo es registrarlo; no hay `if/elif` por tipo.
- [x] **IT-03** — Habilitar solo `01` y rechazar los demás con un error en español sin abrir el portal.
- [x] **IT-04** — Escribir pruebas unitarias del mapeo, de lo habilitado y del rechazo.

## Observaciones

- La guía de remisión no se ofrece en el portal y no figura en el registro.
