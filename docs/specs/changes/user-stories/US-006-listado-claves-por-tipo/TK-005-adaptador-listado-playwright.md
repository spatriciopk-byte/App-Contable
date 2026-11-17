---
id: TK-005
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-005: Adaptador Playwright del listado de comprobantes recibidos

## Descripción

Implementar `ListingFetcher` con Playwright sobre la sesión del portal: filtrar por año, mes, día y tipo, pulsar «Consultar» (reCAPTCHA invisible) y «Descargar reporte», y entregar el `.txt` descargado. Funciona para cualquier tipo registrado, con el valor de selector del registro.

## Dependencias

- `PortalSession` (US-005) — página autenticada.
- Registro de tipos (TK-001) — valor del selector.
- `portal_selectors` (US-005 TK-002) — selectores.
- `AuditLog` (US-004) — registro de cada paso.

## Referencias

- **Arquitectura:** [ADR-001: Estrategia de obtención](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-005: Bitácora mensual](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md)
- **Laboratorio:** [LAB-002: Portal SRI en Línea](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md)
- **Estándares:** [Estándares de seguridad](../../../../standards/security.md) · [Estándares de observabilidad](../../../../standards/observability.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/infrastructure/sri_portal/
│   └── + playwright_listing_fetcher.py        # consulta y descarga del reporte
└── tests/unit/
    └── + test_listing_fetcher_logic.py        # decisiones con página simulada
```

## Plan de implementación

- [ ] **IT-01** — Abrir «Comprobantes electrónicos recibidos» con la sesión y aplicar año, mes, día y tipo.
- [ ] **IT-02** — Pulsar «Consultar» y «Descargar reporte» y devolver el `.txt` recibido.
  El selector del tipo sale del registro, sin ramas por tipo.
- [ ] **IT-03** — Detectar «sin comprobantes» y devolverlo como listado vacío.
- [ ] **IT-04** — Registrar cada paso en la bitácora y las capturas solo en errores.
- [ ] **IT-05** — Aislar las decisiones en funciones puras y probarlas; la prueba con el portal real es manual.

## Observaciones

- Dependencia: TK-001 de esta historia y la sesión de US-005.
