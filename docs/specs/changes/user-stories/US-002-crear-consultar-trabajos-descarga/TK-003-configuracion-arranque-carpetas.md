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

Extender la configuración de arranque (`AppSettings`) con la carpeta de destino de los archivos y la de logs, definidas en `.env.<ambiente>` con las variables `SRI_DESCARGAS_OUTPUT_DIR` y `SRI_DESCARGAS_LOGS_DIR` o con los argumentos `--output-dir` y `--logs-dir` (el argumento prevalece, igual que `--port`). Al arrancar se valida que ambas carpetas se pueden crear y escribir; si no, el motor termina con código 1 y un mensaje en español, sin abrir el puerto. Además se construyen las rutas por cliente y mes de emisión según la estructura de ADR-008.

## Dependencias

- `AppSettings` y `load_app_settings` ([app_settings.py](../../../../../src/sri_descargas/infrastructure/config/app_settings.py), WI-002 y WI-003) — se extienden con los campos nuevos, sin reescribirlos. El ambiente lo elige [ambiente.env](../../../../../ambiente.env) (WI-004).
- Archivos [.env.dev](../../../../../.env.dev), [.env.qa](../../../../../.env.qa) y [.env.prod](../../../../../.env.prod) — contienen los valores por defecto de ambas carpetas; el estándar de dependencias y entorno prohíbe escribirlos como literales en `src/`.
- `main` de [__main__.py](../../../../../src/sri_descargas/__main__.py) — recibe los argumentos nuevos y valida las carpetas antes de `run_server`.
- `pathlib` y `os.path.expandvars` — resolución de `~` y `%LOCALAPPDATA%` en los valores configurados, y comprobación de escritura.
- Estructura `<destino>\<identificación>\<AAAA-MM>\` con `listados`, `xml`, `pdf` y el Excel del mes.

## Referencias

- **Arquitectura:** [ADR-008: Estructura de carpetas de salida](../../../../adr/ADR-008-estructura-carpetas-salida.md) · [ADR-010: Estructura por tipo de archivo y configuración por entorno](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md) · [ADR-005: Bitácora mensual](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md) · [ADR-006: API HTTP local con FastAPI](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [MD-001: Solicitud de descarga](../../../../architecture/api-descargas/models/MD-001-solicitud-descarga.md) · [FL-001: Arranque del servidor](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md#arranque-del-servidor)
- **Estándares:** [ADR-009: Documentación de la API](../../../../adr/ADR-009-documentacion-de-la-api.md) · [Manual de la API](../../../../manual-api/README.md) · [Estándares de dependencias y entorno](../../../../standards/devops.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)
- **Casos de prueba:** [AC-013](./README.md) (TC-046 a TC-049) y [AC-015](./README.md) (TC-054 y TC-055) de la historia.

## Archivos afectados

```text
App-Contable/
├── .env.dev / .env.qa / .env.prod                        # valores de SRI_DESCARGAS_OUTPUT_DIR y SRI_DESCARGAS_LOGS_DIR
├── src/sri_descargas/
│   ├── infrastructure/
│   │   ├── config/
│   │   │   └── ~ app_settings.py                         # campos output_dir y logs_dir, argumentos y expansión de rutas
│   │   └── filesystem/
│   │       ├── + __init__.py                             # resumen del paquete
│   │       ├── + output_layout.py                        # rutas por cliente y mes de emisión
│   │       └── + writable_directory.py                   # crea y comprueba que la carpeta se puede escribir
│   └── ~ __main__.py                                     # argumentos --output-dir y --logs-dir y validación al arrancar
├── tests/
│   ├── unit/
│   │   ├── + test_output_layout.py                       # estructura de ADR-008
│   │   ├── + test_writable_directory.py                  # carpeta nueva, existente y no escribible
│   │   └── ~ test_app_settings.py                        # precedencia argumento > entorno > .env.<ambiente>
│   └── integration/
│       └── + test_arranque_carpetas.py                   # el motor no arranca si no puede escribir
└── docs/manual-api/README.md                             # ~ secciones 3 y 9: variables, argumentos y valores por defecto
```

## Plan de implementación

- [x] **IT-01** — Agregar a `AppSettings` las carpetas de destino y de logs con sus variables de entorno y argumentos.
  Obligatorias y sin valor por defecto en el código: los valores por defecto (Documentos del usuario más `AppContable`, y `%LOCALAPPDATA%\AppContable\logs`) van en `.env.dev`, `.env.qa` y `.env.prod`. Expandir `~` y las variables de entorno de Windows al leerlas. El argumento prevalece sobre el entorno y este sobre `.env.<ambiente>`.
- [x] **IT-02** — Crear `OutputLayout` que construya `<destino>\<identificación>\<AAAA-MM>\` y sus subcarpetas.
  Subcarpetas registradas en una tabla extensible; sin condicionales por tipo.
- [x] **IT-03** — Validar al arrancar que ambas carpetas se pueden crear y escribir; si no, terminar con código 1 y un mensaje en español sin abrir el puerto.
  El mensaje nombra la variable y la carpeta afectadas. Ver «Arranque del servidor» de FL-001. La validación corre en `main` antes de `run_server`.
- [x] **IT-04** — Escribir pruebas de precedencia argumento sobre entorno, valores por defecto de los `.env.<ambiente>` y rutas con `tmp_path`.
  Sin escribir fuera de `tmp_path`.
- [x] **IT-05** — Documentar en el manual (sección 3 y sección 9) las variables, argumentos y valores por defecto de las carpetas de destino y de logs.
  Mantener coherente con el contrato técnico MD-001 y con ADR-008.

## Observaciones

- Esta tarea se actualizó el 2026-11-16: el plan original extendía `ServerSettings` en `interfaces/api/settings.py`, que se reemplazó por `AppSettings` en WI-002 y WI-003. Las tareas TK-004, TK-005 y TK-006 no referencian la clase anterior.
- Los nombres de las variables y de los argumentos siguen siendo los del contrato técnico (AC-013 de la historia).
