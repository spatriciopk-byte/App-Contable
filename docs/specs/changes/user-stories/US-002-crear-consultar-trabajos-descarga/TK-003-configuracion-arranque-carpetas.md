---
id: TK-003
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-003: Configuración de arranque: carpetas de destino y de logs

## Descripción

Extender la configuración del servidor con la carpeta de destino de los archivos y la de logs, configurables por variable de entorno (`SRI_DESCARGAS_OUTPUT_DIR`, `SRI_DESCARGAS_LOGS_DIR`) o argumento (`--output-dir`, `--logs-dir`; el argumento prevalece), validar al arrancar que se pueden crear y escribir (si no, el servidor termina con un mensaje en español) y construir las rutas por cliente y mes de emisión según la estructura de ADR-008.

## Dependencias

- `ServerSettings` (US-001 TK-004) — se extiende con los campos nuevos, sin reescribirlo.
- `pathlib` y `os` — resolución y comprobación de carpetas.
- Estructura `<destino>\<identificación>\<AAAA-MM>\` con `listados`, `xml`, `pdf` y el Excel del mes.
- Ubicación de logs de la bitácora: `%LOCALAPPDATA%\AppContable\logs\` por defecto.

## Referencias

- **Arquitectura:** [ADR-008: Estructura de carpetas de salida](../../../../adr/ADR-008-estructura-carpetas-salida.md) · [ADR-005: Bitácora mensual](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md) · [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [MD-001: Solicitud de descarga](../../../../architecture/api-descargas/models/MD-001-solicitud-descarga.md) · [FL-001: Arranque del servidor](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md#arranque-del-servidor)
- **Estándares:** [ADR-009: Documentación de la API](../../../../adr/ADR-009-documentacion-de-la-api.md) · [Manual de la API](../../../../manual-api/README.md) · [Estándares de API](../../../../standards/api.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── interfaces/api/
│   │   ├── ~ settings.py                     # carpetas de destino y de logs
│   │   └── ~ server.py                       # validación de carpetas al arrancar
│   └── infrastructure/filesystem/
│       ├── + __init__.py                     # resumen del paquete
│       └── + output_layout.py                # rutas por cliente y mes de emisión
└── tests/
    ├── unit/
    │   ├── + test_output_layout.py           # estructura de ADR-008
    │   └── + test_server_settings_paths.py   # entorno, argumento y valores por defecto
    └── integration/api/
        └── + test_arranque_carpetas.py       # servidor no arranca si no puede escribir
├── ~ docs/manual-api/README.md              # manual de uso y estado de disponibilidad
```

## Plan de implementación

- [ ] **IT-01** — Agregar a `ServerSettings` las carpetas de destino y de logs con sus variables de entorno y argumentos.
  Por defecto: carpeta Documentos del usuario más `AppContable`, y `%LOCALAPPDATA%\AppContable\logs`.
- [ ] **IT-02** — Crear `OutputLayout` que construya `<destino>\<identificación>\<AAAA-MM>\` y sus subcarpetas.
  Subcarpetas registradas en una tabla extensible; sin condicionales por tipo.
- [ ] **IT-03** — Validar al arrancar que ambas carpetas se pueden crear y escribir; si no, terminar con un mensaje en español sin abrir el puerto.
  Ver «Arranque del servidor» de FL-001.
- [ ] **IT-04** — Escribir pruebas de precedencia argumento sobre entorno, valores por defecto y rutas con `tmp_path`.
  Sin escribir fuera de `tmp_path`.
- [ ] **IT-05** — Documentar en el manual (sección 3 y sección 9) las variables, argumentos y valores por defecto de las carpetas de destino y de logs.
  Mantener coherente con el contrato técnico MD-001 y con ADR-008.
