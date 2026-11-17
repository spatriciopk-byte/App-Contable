---
id: TK-002
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-002: Clasificación de la respuesta en estados de clave, sin ramas por tipo

## Descripción

Convertir la autorización devuelta por el SRI en el resultado de la clave: `DESCARGADO` si está `AUTORIZADO`, `NO_AUTORIZADO` con el estado del SRI, o `FALTANTE` con motivo `FUERA_DE_RANGO` cuando el SRI responde `RECHAZADA` con el mensaje de identificador `80`; conservando el mensaje del SRI. La clasificación es independiente del tipo de comprobante y se expresa como una lista de reglas, no como cadenas `if/elif`.

## Dependencias

- `AuthorizationResponse` (TK-001) — entrada de la clasificación.
- `NotDownloadedKey`, `SriMessage` y `KeyFinalStatus` (dominio) — resultado que se conserva para el resumen.
- Reglas de estado de FR-014 y FR-020 del SRS-001.

## Referencias

- **Arquitectura:** [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/domain/
│   └── + voucher_classification.py            # reglas ordenadas de clasificación
└── tests/unit/
    └── + test_voucher_classification.py       # AUTORIZADO, NO_AUTORIZADO, mensaje 80
```

## Plan de implementación

- [ ] **IT-01** — Definir el resultado de clasificación (descargado o no descargado con estado, motivo, mensaje del SRI e intentos).
- [ ] **IT-02** — Implementar las reglas en una tabla ordenada: mensaje 80 → `FALTANTE` `FUERA_DE_RANGO`; estado distinto de `AUTORIZADO` → `NO_AUTORIZADO`; `AUTORIZADO` → descargado.
  Sin ramas por tipo de comprobante.
- [ ] **IT-03** — Conservar identificador, mensaje e información adicional del SRI en toda clave no descargada.
- [ ] **IT-04** — Escribir pruebas unitarias con respuestas grabadas del SRI de cada caso.

## Observaciones

- Dependencia: TK-001 de esta historia.
