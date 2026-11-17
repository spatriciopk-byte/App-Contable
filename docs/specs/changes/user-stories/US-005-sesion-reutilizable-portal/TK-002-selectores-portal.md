---
id: TK-002
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-002: URLs y selectores del portal en un único módulo

## Descripción

Reunir en un solo módulo del adaptador del portal todas las URLs y los selectores observados en LAB-002, para que un cambio del portal se corrija en un único lugar y el chequeo de arquitectura lo exija.

## Dependencias

- `scripts/arch/verify.py` — chequeo `security/CR-004`.
- Selectores y URLs observados en LAB-002 (identificación, clave, enviar, año, mes, día, tipo, consultar, descargar).

## Referencias

- **Laboratorio:** [LAB-002: Portal SRI en Línea](../../../../../tests/laboratorios/LAB-002-portal-comprobantes-recibidos/README.md)
- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-001: Estrategia de obtención](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md)
- **Estándares:** [Estándares de seguridad](../../../../standards/security.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/infrastructure/sri_portal/
│   └── + portal_selectors.py                  # URLs y selectores centralizados
├── scripts/arch/checks/
│   └── ~ security.py                          # CR-004 deja de ser «aún no hay código»
└── tests/unit/
    └── + test_portal_selectors.py             # constantes presentes y sin literales sueltos
```

## Plan de implementación

- [x] **IT-01** — Crear `portal_selectors.py` con las URLs del portal y los selectores de login y de la consulta de comprobantes recibidos.
  Valores tomados de LAB-002; el código de `src/` no importa del laboratorio.
- [x] **IT-02** — Activar `security/CR-004` en el runner de arquitectura para el módulo nuevo.
- [x] **IT-03** — Escribir una prueba que verifique que el resto del adaptador no contiene URLs ni selectores literales.

## Observaciones

- Los valores del selector de tipo del portal se mapean a `VoucherType` en US-006.
