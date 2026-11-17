---
id: TK-005
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-005: Caso de uso DownloadVoucherXml y prueba de integración

## Descripción

Orquestar la descarga de una clave: reutilizar un XML existente, consultar con reintentos, clasificar la respuesta, guardar el XML y devolver el resultado de la clave. Funciona para cualquier tipo de comprobante. Se cubre con una prueba de integración sobre respuestas grabadas del SRI.

## Dependencias

- `AuthorizationService`, política de reintentos, clasificación y `VoucherXmlStore` (TK-001 a TK-004) — piezas que se orquestan.
- `respx` — HTTP simulado para la prueba de integración.
- `KeyStateRepository` (US-003) — destino del estado de cada clave.

## Referencias

- **Arquitectura:** [ADR-004: Cliente SOAP propio](../../../../adr/ADR-004-cliente-soap-propio-httpx-lxml.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Laboratorio:** [LAB-001: Web service de autorización](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/application/use_cases/
│   └── + download_voucher_xml.py              # DownloadVoucherXml
└── tests/
    ├── unit/+ test_download_voucher_xml.py        # orquestación con dobles
    └── integration/+ test_descarga_xml_sri.py     # respuestas grabadas y respx
```

## Plan de implementación

- [ ] **IT-01** — Implementar `DownloadVoucherXml` con las piezas inyectadas por puerto, sin ramas por tipo.
- [ ] **IT-02** — Reutilizar el XML existente válido antes de consultar al web service.
- [ ] **IT-03** — Devolver el resultado de la clave y registrar el estado en `KeyStateRepository`.
- [ ] **IT-04** — Escribir la prueba de integración con respuestas grabadas: autorizada, no autorizada, mensaje 80, 302 transitorio y agotamiento de reintentos.
- [ ] **IT-05** — Verificar 0 consultas para una clave con XML ya existente válido.

## Observaciones

- Dependencia: TK-001 a TK-004 de esta historia.
