---
id: TK-003
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-003: Capturas de pantalla solo en errores y verificación de salida por la bitácora

## Descripción

Agregar el puerto de captura de pantalla y hacer que la bitácora lo invoque únicamente cuando registra un evento con estado `ERROR`, guardando la captura en `capturas\` con el nombre del estándar y su ruta relativa en el evento. Verificar con el runner de arquitectura que `src/` no usa `print()` fuera de la capa de interfaces.

## Dependencias

- `AuditLog` (TK-001 y TK-002) — registra los eventos de error.
- `ScreenshotCapturer` (puerto nuevo) — el adaptador real con Playwright llega con la sesión del portal (US-005).
- `scripts/arch/verify.py` — comprobación `observability/CR-007`.

## Referencias

- **Arquitectura:** [ADR-005: Bitácora mensual](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Estándares:** [Estándares de observabilidad](../../../../standards/observability.md) · [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── application/ports/
│   │   └── + screenshot_capturer.py           # puerto de captura
│   └── infrastructure/logging/
│       └── ~ monthly_audit_log.py             # captura solo en ERROR
├── scripts/arch/checks/
│   └── ~ observability.py                     # CR-007 sin print() (si aún no está activo)
└── tests/unit/
    └── + test_audit_screenshots.py            # captura solo en ERROR, nombre y ruta
```

## Plan de implementación

- [x] **IT-01** — Definir el puerto `ScreenshotCapturer` y una implementación de prueba que escribe un archivo.
- [x] **IT-02** — Hacer que la bitácora solicite la captura únicamente en eventos `ERROR` y guarde `capturas\<AAAAMMDD-HHMMSS-mmm>_<id>_pNN_<paso>.png`.
  La ruta relativa viaja en el evento.
- [x] **IT-03** — Registrar el error de captura sin interrumpir la ejecución si la captura falla.
- [x] **IT-04** — Activar o confirmar `observability/CR-007` en `verify.py`: sin `print()` en `src/` fuera de interfaces.
- [x] **IT-05** — Escribir pruebas unitarias: ninguna captura en eventos distintos de `ERROR` y nombre del archivo.

## Observaciones

- El adaptador de captura con Playwright se implementa en US-005 sobre este puerto.
