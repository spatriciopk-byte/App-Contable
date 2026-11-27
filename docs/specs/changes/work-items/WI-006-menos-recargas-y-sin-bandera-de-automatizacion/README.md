---
id: WI-006
type: work-item
status: Ready
kind: optimization
repository: App-Contable
assignee: "Patricio"
---
# WI-006: Menos recargas del portal y Edge sin bandera de automatización

## Descripción

Con las consultas día por día (WI-005), cada día volvía a abrir el formulario del portal y generaba un reCAPTCHA nuevo, y Edge arrancaba con la bandera de automatización de Playwright. Ambas cosas bajan la confianza del reCAPTCHA y provocan avisos intermitentes de «Captcha incorrecta». Se reduce el número de recargas y se quita la bandera.

## Criterios de aceptación

- **AC-001 (Eficiencia de rendimiento):** El sistema DEBE reutilizar el formulario abierto entre consultas consecutivas mientras la anterior termine sin avisos del portal.
- **AC-002 (Fiabilidad):** El sistema DEBE recargar el formulario después de una consulta que dejó un aviso del portal («No existen datos…» o cualquier otro).
- **AC-003 (Seguridad):** Edge DEBE abrirse sin la bandera `--enable-automation`.

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/infrastructure/sri_portal/
│   ├── ~ playwright_listing_fetcher.py     # reutiliza el formulario entre consultas
│   └── ~ playwright_portal_session.py      # quita --enable-automation
└── tests/unit/
    └── ~ test_listing_fetcher_logic.py     # reutilización y recarga tras aviso
```

## Plan de implementación

- [x] **IT-01** — Reutilizar el formulario entre consultas sin avisos
- [x] **IT-02** — Quitar `--enable-automation` al abrir Edge
- [x] **IT-03** — Pruebas unitarias de la reutilización del formulario

## Observaciones

- El efecto sobre «Captcha incorrecta» se verifica a mano contra el portal; no hay garantía de que desaparezca.
