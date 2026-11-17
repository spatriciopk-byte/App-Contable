---
id: TK-006
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-006: Composición en create_app, reintento con estado real y prueba de integración

## Descripción

Elegir el ejecutor real o el simulado según la configuración al crear la aplicación, conectar el estado real de las claves al reintento de US-003 y cubrir el flujo completo con una prueba de integración de la API usando dobles de sesión, listado y descargador.

## Dependencias

- `create_app` (US-001 a US-003) — fábrica de la aplicación.
- `RealJobRunner` (TK-003 y TK-005) y estado de claves (TK-001).
- `RetryMissingKeys` (US-003) — reintento sobre claves `FALTANTE`.
- `AppSettings` — opción para elegir el ejecutor.

## Referencias

- **Arquitectura:** [ADR-006: API HTTP local](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) · [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md)
- **Contrato:** [API-001: trabajos de descarga](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── infrastructure/config/
│   │   └── ~ app_settings.py                  # ejecutor real o simulado
│   └── interfaces/api/
│       └── ~ app.py                           # composición del ejecutor
├── docs/manual-api/
│   └── ~ README.md                            # ejecutor real y modo simulado
└── tests/integration/api/
    └── + test_descarga_real_con_dobles.py     # POST, GET, DELETE y retry de punta a punta
```

## Plan de implementación

- [ ] **IT-01** — Agregar la opción de configuración para elegir el ejecutor y componerlo en `create_app`.
  El simulado sigue disponible para probar la API.
- [ ] **IT-02** — Alimentar el almacén de claves con el estado real para que el reintento solo consulte `FALTANTE` sin portal ni clave del SRI.
- [ ] **IT-03** — Escribir la prueba de integración de la API: crear, consultar, cancelar y reintentar con dobles.
- [ ] **IT-04** — Actualizar el manual de la API sobre el ejecutor real y el modo simulado.
  Según ADR-009, todo cambio de comportamiento de la API actualiza el manual.

## Observaciones

- Dependencia: TK-001 a TK-005 de esta historia.
