---
id: WI-009
type: work-item
status: Ready
kind: bug-fix
repository: App-Contable
assignee: "Patricio"
---
# WI-009: Ajustes de la descarga desde un listado subido

## Descripción

Cierra las observaciones que dejaron las puertas de cierre de [US-015](../../user-stories/US-015-descarga-desde-listado-subido/README.md) (`code-review` y `coverage-verify`) y un hueco que apareció al probar el endpoint: con `download_mode=PENDING`, una clave marcada `DESCARGADO` en memoria no se vuelve a descargar aunque su XML ya no esté en disco.

## Fuera de alcance

- Ignorar los campos de formulario con nombre vacío (queda como observación abierta).
- Casos de prueba `TC-XXX` de la US-015 (`/test-define`).

## Criterios de aceptación

- **AC-001 (Mantenibilidad):** El alias `StepRecorder` DEBE definirse en un solo lugar de la capa de aplicación (`application/ports/job_runner.py`) y los módulos del portal DEBEN importarlo de ahí.
- **AC-002 (Seguridad):** El `413 LISTING_TOO_LARGE` por `Content-Length` DEBE responderse aunque la petición no traiga la cabecera `Authorization`, sin leer el cuerpo.
- **AC-003 (Adecuación funcional):** `POST /v1/downloads/from-listing` DEBE recortar los espacios de `identification` antes de validarla y compararla con el receptor del archivo.
- **AC-004 (Fiabilidad):** Un trabajo `LISTING` en cola o en curso DEBE poder cancelarse con `DELETE /v1/downloads/{job_id}` y quedar `CANCELLED`.
- **AC-005 (Seguridad):** La bitácora de un trabajo `LISTING` DEBE registrar la identificación parcialmente oculta y solo conteos, sin claves de acceso ni el contenido del listado; y el archivo subido NO DEBE quedar en disco.
- **AC-006 (Fiabilidad):** En los modos `PENDING` y `ALL`, una clave en estado `DESCARGADO` cuyo XML no existe o no es válido en la carpeta de su mes DEBE descargarse de nuevo.
- **AC-007 (Mantenibilidad):** El manual de la API, `API-003` y el README de `api-descargas` DEBEN reflejar los cambios de AC-002, AC-003 y AC-006.

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── application/ports/~ job_runner.py                      # + StepRecorder
│   ├── application/use_cases/~ download_from_listing.py       # claves sin XML se vuelven a descargar
│   ├── application/use_cases/~ download_voucher_xml.py        # has_valid_xml
│   ├── infrastructure/sri_portal/~ portal_login.py            # importa StepRecorder
│   └── interfaces/api/
│       ├── ~ listing_size_limit.py                            # 413 sin exigir Authorization
│       └── routers/~ downloads.py                             # recorta identification
├── tests/ (unit e integration de cada cambio)
└── docs/ (manual-api, API-003, README de api-descargas)
```

## Plan de implementación

- [x] **IT-01** — Mover `StepRecorder` al puerto `job_runner` y reutilizarlo
- [x] **IT-02** — Aplicar el límite de tamaño por `Content-Length` sin exigir `Authorization`
- [x] **IT-03** — Recortar `identification` en el endpoint
- [x] **IT-04** — Re-descargar claves `DESCARGADO` sin XML válido en `PENDING` y `ALL`
- [x] **IT-05** — Pruebas de cancelación, bitácora y archivo no conservado
- [x] **IT-06** — Documentación (manual, `API-003`, README de la capability)

## Observaciones

Sin pendientes documentados.
