---
id: WI-007
type: work-item
status: Ready
kind: optimization
repository: App-Contable
assignee: "Patricio"
---
# WI-007: Perfil de Edge nuevo en cada trabajo

## Descripción

El perfil persistente del bot (uno por identificación, reutilizado entre trabajos) acumulaba estado y el portal respondía «Captcha incorrecta» de forma repetida. Una prueba con un perfil vacío recorrió los mismos días sin ese aviso. Se pasa a un perfil nuevo en cada trabajo: se borra el anterior al empezar y el actual al terminar, de modo que tampoco queda la sesión del SRI en disco.

Esto sustituye la decisión de «perfil persistente por RUC» de [ADR-001](../../../../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) y la reutilización de sesión de US-005; el inicio de sesión se hace en cada trabajo, con un solo intento.

## Fuera de alcance

- Renombrar `SRI_DESCARGAS_PROFILES_DIR` o `--profiles-dir`: se conservan; ahora indican dónde se crea el perfil de cada trabajo.
- Cambiar `ensure_logged_in`: conserva su rama de sesión vigente, que con un perfil nuevo ya no se usa.

## Criterios de aceptación

- **AC-001 (Fiabilidad):** Antes de abrir Edge, el sistema DEBE borrar el perfil anterior de la identificación y empezar con uno nuevo.
- **AC-002 (Seguridad):** Al terminar el trabajo, haya salido bien, fallado o sido cancelado, el sistema DEBE borrar el perfil y cerrar el navegador.
- **AC-003 (Fiabilidad):** Si el perfil anterior no se puede borrar, el trabajo DEBE fallar con `STORAGE_ERROR` y un mensaje en español, sin abrir el navegador.
- **AC-004 (Mantenibilidad):** El manual de la API, el flujo `FL-001`, los archivos `.env.<ambiente>`, la documentación de la configuración y ADR-001 DEBEN describir el perfil nuevo por trabajo.

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/infrastructure/
│   ├── sri_portal/~ playwright_portal_session.py   # borra el perfil al empezar y al terminar
│   └── config/~ app_settings.py                    # documentación de profiles_dir
├── tests/unit/~ test_portal_session_logic.py       # pruebas del borrado
├── .env.dev, .env.qa, .env.prod                    # comentario de SRI_DESCARGAS_PROFILES_DIR
└── docs/
    ├── manual-api/README.md
    ├── architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md
    └── adr/ADR-001-estrategia-obtencion-comprobantes-sri.md
```

## Plan de implementación

- [x] **IT-01** — Borrar el perfil anterior antes de abrir Edge y el actual al terminar
- [x] **IT-02** — Fallar con `STORAGE_ERROR` si no se puede borrar
- [x] **IT-03** — Pruebas unitarias del borrado
- [x] **IT-04** — Actualizar manual, flujo, `.env.<ambiente>`, docstring de configuración y ADR-001

## Observaciones

- La mejora frente a «Captcha incorrecta» se comprobó con un perfil nuevo contra el portal real, pero con varios cambios a la vez (ver WI-006); no hay garantía de que desaparezca por completo.
