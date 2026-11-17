---
id: TK-003
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-003: Lectura del listado .txt del portal

## Descripción

Leer el `.txt` del portal (tabuladores, Latin-1, encabezado y 12 columnas), extraer las claves de acceso, marcar como `INVÁLIDA` las que no pasan la validación y registrar cada clave válida una sola vez con su tipo y su mes de emisión.

## Dependencias

- `access_key` (TK-002) — validación y mes de emisión.
- `KeyFinalStatus` y `NotDownloadedKey` (dominio) — estado `INVALID`.
- Listados anonimizados de LAB-002 — fixtures de pruebas.

## Referencias

- **Arquitectura:** [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md)
- **Laboratorio:** [LAB-002: Portal SRI en Línea](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md)
- **Estándares:** [Estándares de seguridad](../../../../standards/security.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/domain/
│   └── + voucher_listing.py                   # filas del listado y clasificación de claves
└── tests/
    ├── unit/+ test_voucher_listing.py             # duplicadas, inválidas, 0 comprobantes
    └── integration/fixtures/                      # listados anonimizados
```

## Plan de implementación

- [ ] **IT-01** — Leer el listado con codificación Latin-1 y separador de tabulación, validando el encabezado de 12 columnas.
- [ ] **IT-02** — Extraer `CLAVE_ACCESO` y el tipo de cada fila; descartar filas sin clave.
- [ ] **IT-03** — Marcar `INVÁLIDA` las claves inválidas y registrar una sola vez cada válida.
  Una misma clave no se registra dos veces para el mismo cliente.
- [ ] **IT-04** — Asignar a cada clave el mes de emisión que indica la propia clave.
- [ ] **IT-05** — Escribir pruebas unitarias con listados anonimizados que incluyan duplicadas, inválidas y vacíos.
  Los fixtures no contienen datos reales (LOPDP).

## Observaciones

- Dependencia: TK-002 de esta historia.
