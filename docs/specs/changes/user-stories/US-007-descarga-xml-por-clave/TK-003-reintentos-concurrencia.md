---
id: TK-003
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-003: Reintentos con espera creciente y concurrencia limitada

## Descripción

Aplicar al cliente de autorización una política de reintentos: como máximo 6 intentos por clave con esperas crecientes de 1 a 32 s ante tiempo agotado, redirecciones, errores 5xx o 429, y dejar la clave `FALTANTE` si se agotan. Limitar las consultas simultáneas para respetar al SRI.

## Dependencias

- `AuthorizationService` (TK-001) — operación que se reintenta.
- `threading` / `concurrent.futures` — concurrencia limitada (alrededor de 5 consultas simultáneas, según LAB-001).
- `Clock` o función de espera inyectable — pruebas sin esperar.

## Referencias

- **Arquitectura:** [ADR-004: Cliente SOAP propio](../../../../adr/ADR-004-cliente-soap-propio-httpx-lxml.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Laboratorio:** [LAB-001: Web service de autorización](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/infrastructure/http/
│   └── + retry_policy.py                      # reintentos y esperas crecientes
└── tests/unit/
    └── + test_retry_policy.py                 # timeout, 3xx, 5xx, 429 y agotamiento
```

## Plan de implementación

- [ ] **IT-01** — Implementar la política de reintentos con esperas crecientes de 1 a 32 s y máximo 6 intentos, con la espera inyectable.
- [ ] **IT-02** — Reintentar solo ante tiempo agotado, redirección, 5xx y 429; no reintentar errores definitivos.
- [ ] **IT-03** — Aplicar un límite de consultas simultáneas configurable.
- [ ] **IT-04** — Escribir pruebas unitarias con fallos simulados y verificación de las esperas y del agotamiento.

## Observaciones

- Dependencia: TK-001 de esta historia.
