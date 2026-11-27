---
id: WI-008
type: work-item
status: Ready
kind: optimization
repository: App-Contable
assignee: "Patricio"
---
# WI-008: Reiniciar la sesión y continuar cuando el SRI rechaza el captcha

## Descripción

El portal responde de forma intermitente «Captcha incorrecta» al consultar un listado, y el trabajo terminaba `FAILED` a mitad del rango (por ejemplo, en el día 12 de un período que llegaba al 14). Ahora, ante ese aviso, el sistema espera con pausas crecientes, cierra Edge, vuelve a iniciar sesión con un perfil nuevo y repite la misma consulta, de modo que el recorrido continúa donde se quedó. No resuelve el captcha por su cuenta ni simula comportamiento humano: solo espera y reintenta.

## Fuera de alcance

- Pasar el trabajo a `AWAITING_CAPTCHA` para que una persona pulse «Consultar» tras agotar las esperas (queda como `FAILED` con el aviso del SRI).
- Reintentos de otros avisos del portal: solo «Captcha incorrecta».

## Reglas de negocio

- **BR-01:** El sistema NO DEBE resolver el captcha con servicios ni simular la interacción de una persona. → verificado por AC-001

## Criterios de aceptación

- **AC-001 (Seguridad):** Ante «Captcha incorrecta», el sistema DEBE esperar, cerrar Edge, iniciar sesión de nuevo con un perfil nuevo y repetir la misma consulta (mismo tipo, mes y día), sin usar servicios de captcha.
- **AC-002 (Fiabilidad):** Las esperas DEBEN ser crecientes (20, 40, 80, 160 y 300 s) y, al agotarlas, el trabajo DEBE terminar `FAILED` con el aviso literal del SRI.
- **AC-003 (Fiabilidad):** Lo ya obtenido antes del rechazo NO DEBE perderse ni repetirse: el recorrido continúa desde la consulta que falló.
- **AC-004 (Fiabilidad):** Una cancelación durante la espera DEBE detener el reintento sin volver a iniciar sesión.
- **AC-005 (Observabilidad):** Cada reintento DEBE quedar en la bitácora con su número y la espera, y el paso del listado DEBE indicar el día consultado (`listado-01-2026-11-12`).
- **AC-006 (Mantenibilidad):** El manual de la API y el flujo `FL-001` DEBEN describir el reintento.

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/~ job_errors.py                                   # + CaptchaRejectedError
│   └── infrastructure/
│       ├── sri_portal/+ reconnecting_listing_fetcher.py         # espera, reinicia la sesión y repite
│       ├── sri_portal/~ playwright_listing_fetcher.py           # lanza CaptchaRejectedError; día en el paso
│       ├── ~ real_job_runner.py                                 # usa el listador que reconecta
│       └── ~ real_runner_factory.py
├── tests/unit/
│   ├── + test_reconnecting_listing_fetcher.py
│   ├── ~ test_listing_fetcher_logic.py
│   └── ~ real_runner_support.py
└── docs/ (manual-api/README.md, architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)
```

## Plan de implementación

- [x] **IT-01** — Error propio `CaptchaRejectedError` y detección del aviso «Captcha incorrecta»
- [x] **IT-02** — Listador que espera con pausas crecientes, reinicia la sesión y repite la consulta
- [x] **IT-03** — Conectarlo en el ejecutor real y su fábrica
- [x] **IT-04** — Día en el nombre y detalle del paso de la bitácora
- [x] **IT-05** — Pruebas unitarias y documentación

## Observaciones

- Las esperas suman unos 10 minutos como máximo por captcha rechazado. Si se quiere más o menos, se ajusta `DEFAULT_WAITS_SECONDS`.
- No se ha probado de punta a punta contra el portal real con este cambio.
