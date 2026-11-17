---
id: TK-001
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-001: Cliente SOAP del web service de autorización

## Descripción

Implementar el puerto de consulta de autorización con un cliente propio (httpx + lxml) que envía la clave de acceso al web service público del SRI y devuelve la autorización completa, sin iniciar sesión en el portal. Nunca sigue redirecciones y solo se conecta a dominios de la lista blanca.

## Dependencias

- `create_guarded_client` y `OutboundUrlGuard` — conexiones solo a dominios permitidos.
- `lxml` — construcción y lectura del sobre SOAP.
- Respuestas grabadas del SRI (anonimizadas) — fixtures de integración.
- `ErrorCode.SRI_UNAVAILABLE` — error de ejecución cuando el servicio no responde.

## Referencias

- **Arquitectura:** [ADR-004: Cliente SOAP propio](../../../../adr/ADR-004-cliente-soap-propio-httpx-lxml.md) · [ADR-011: Lista blanca](../../../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md)
- **Laboratorio:** [LAB-001: Web service de autorización](../../../../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md)
- **Estándares:** [Estándares de seguridad](../../../../standards/security.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   └── + authorization_response.py        # estado, número, fecha, ambiente, comprobante, mensajes
│   ├── application/ports/
│   │   └── + authorization_service.py         # puerto AuthorizationService
│   └── infrastructure/sri_web_service/
│       └── + soap_authorization_client.py     # sobre SOAP, respuesta y errores
└── tests/
    ├── unit/+ test_soap_authorization_client.py   # sobre y lectura con HTTP simulado
    └── integration/fixtures/                      # respuestas grabadas y anonimizadas
```

## Plan de implementación

- [ ] **IT-01** — Definir `AuthorizationResponse` (estado, número, fecha, ambiente, XML del comprobante y mensajes del SRI) y el puerto `AuthorizationService`.
- [ ] **IT-02** — Implementar el cliente SOAP con httpx y lxml, con la URL del servicio en un único lugar de configuración.
  No se siguen redirecciones: una respuesta 3xx es un fallo transitorio que se reintenta (hallazgo de LAB-001).
- [ ] **IT-03** — Leer la respuesta: autorizaciones y mensajes con identificador, mensaje e información adicional.
  Soportar las versiones de XML 1.1.0 y 2.1.0 observadas en LAB-001.
- [ ] **IT-04** — Usar el cliente protegido por la lista blanca para todas las consultas.
- [ ] **IT-05** — Escribir pruebas unitarias con `respx` y fixtures anonimizados de ambas versiones.

## Observaciones

- LAB-001 sigue sin conclusión sobre comprobantes antiguos; no bloquea esta tarea (se reportan como `FALTANTE` según el SRS-001).
