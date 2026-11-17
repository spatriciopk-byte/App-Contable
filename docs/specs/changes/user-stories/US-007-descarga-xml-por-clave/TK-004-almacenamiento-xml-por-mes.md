---
id: TK-004
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-004: Guardado del XML por mes de emisión y reutilización de XML existentes

## Descripción

Guardar cada XML autorizado en `<destino>\<identificación>\<AAAA-MM>\xml\<clave>.xml`, según el mes de emisión que indica la propia clave, con la autorización completa; y, si ya existe un XML de una clave aún no registrada, validarlo y registrarlo sin consultar al web service (si es inválido, se descarga de nuevo). Un error de escritura se informa como `STORAGE_ERROR`.

## Dependencias

- `OutputLayout` y `writable_directory` — carpetas por cliente y mes (ADR-008).
- `ErrorCode.STORAGE_ERROR` — error de escritura.
- `lxml` — validación del XML existente.
- Dígitos 1–8 de la clave de acceso — mes de emisión (BR-04).

## Referencias

- **Arquitectura:** [ADR-008: Carpetas de salida](../../../../adr/ADR-008-estructura-carpetas-salida.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   └── + access_key.py                    # mes de emisión de la clave
│   ├── application/ports/
│   │   └── + voucher_xml_store.py             # puerto de guardado y lectura de XML
│   └── infrastructure/filesystem/
│       └── + xml_voucher_store.py             # escritura atómica y validación
└── tests/unit/
    ├── + test_access_key.py                   # mes de emisión
    └── + test_xml_voucher_store.py            # ruta, XML válido, corrupto, STORAGE_ERROR
```

## Plan de implementación

- [ ] **IT-01** — Calcular el mes de emisión (`AAAA-MM`) desde los dígitos 1–8 de la clave en un módulo de dominio reutilizable.
  US-006 lo reutiliza para la validación de claves.
- [ ] **IT-02** — Definir el puerto `VoucherXmlStore` e implementarlo con escritura atómica en `xml\<clave>.xml`.
- [ ] **IT-03** — Detectar un XML ya existente de una clave no registrada, validar que sea una autorización válida y registrarlo sin consultar; si no es válido, indicar que se descargue de nuevo.
- [ ] **IT-04** — Convertir errores de disco en `STORAGE_ERROR`.
- [ ] **IT-05** — Escribir pruebas unitarias con `tmp_path`.

## Observaciones

- Las claves se identifican por su clave de acceso: la misma clave no se guarda dos veces para el mismo cliente (BR-02).
