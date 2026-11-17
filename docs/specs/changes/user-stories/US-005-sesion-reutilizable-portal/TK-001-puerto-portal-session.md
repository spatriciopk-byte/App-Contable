---
id: TK-001
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-001: Puerto PortalSession y credenciales efímeras

## Descripción

Definir el puerto `PortalSession` con el que cualquier consulta del portal abre y cierra una sesión del cliente, sin conocer Playwright ni el portal, y el objeto de credenciales que vive solo en memoria durante el trabajo. Incluye los errores de la sesión (credenciales rechazadas, captcha vencido) expresados con los códigos de ejecución existentes.

## Dependencias

- `JobFailedError` y `ErrorCode` (dominio) — `SRI_CREDENTIALS_REJECTED` y `CAPTCHA_TIMEOUT` ya existen.
- `ProgressReporter` (puerto `JobRunner`) — avisa `awaiting_captcha` y `captcha_resolved`.
- `mask_identification` (dominio) — identificación parcialmente oculta en mensajes.

## Referencias

- **Arquitectura:** [ADR-001: Estrategia de obtención](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Laboratorio:** [LAB-002: Portal SRI en Línea](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md)
- **Estándares:** [Estándares de seguridad](../../../../standards/security.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   └── + portal_credentials.py            # identificación y clave solo en memoria (sin repr)
│   └── application/ports/
│       └── + portal_session.py                # puerto PortalSession
└── tests/unit/
    └── + test_portal_credentials.py           # la clave no aparece en repr ni en str
```

## Plan de implementación

- [x] **IT-01** — Crear `PortalCredentials` con la clave excluida de `repr`, `str` y de cualquier serialización.
- [x] **IT-02** — Definir el puerto `PortalSession`: abrir la sesión con las credenciales y un reportero de captcha, entregar la página autenticada y cerrarla.
  Contrato reutilizable por el listado de cualquier tipo de comprobante.
- [x] **IT-03** — Documentar en el puerto los errores que lanza: `SRI_CREDENTIALS_REJECTED` y `CAPTCHA_TIMEOUT`.
- [x] **IT-04** — Escribir pruebas unitarias de que la clave no se filtra por `repr`, `str` ni logs.

## Observaciones

- Los adaptadores concretos son de TK-003 y TK-004.
