---
id: WI-010
type: work-item
status: Ready
kind: bug-fix
repository: App-Contable
assignee: "Patricio"
---
# WI-010: Ignorar los campos de formulario sin nombre en la descarga desde un listado

## Descripción

Algunos clientes HTTP, como Postman con una fila vacía marcada, envían una parte de formulario sin nombre. `POST /v1/downloads/from-listing` la rechazaba con `422 INVALID_PARAMETERS` («campo desconocido»). Una parte sin nombre no es un campo del usuario: se ignora. Los campos con nombre desconocido (por ejemplo `sri_password`) siguen rechazándose. Sale de las observaciones abiertas de [US-015](../../user-stories/US-015-descarga-desde-listado-subido/README.md) y [WI-009](../WI-009-ajustes-de-la-descarga-desde-listado/README.md).

## Criterios de aceptación

- **AC-001 (Interoperabilidad):** El endpoint DEBE ignorar las partes del formulario cuyo nombre esté vacío y procesar el resto de la petición con normalidad.
- **AC-002 (Seguridad):** El endpoint DEBE seguir rechazando con `422 INVALID_PARAMETERS` cualquier campo con nombre desconocido, sin repetir su valor.
- **AC-003 (Mantenibilidad):** El manual de la API DEBE decir que las partes sin nombre se ignoran.

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/interfaces/api/routers/~ downloads.py   # ignora nombres vacíos
├── tests/integration/api/~ test_from_listing.py
└── docs/ (manual-api/README.md, apis/API-003-descarga-desde-listado.md)
```

## Plan de implementación

- [x] **IT-01** — Prueba: una parte sin nombre se ignora y un campo desconocido sigue rechazándose
- [x] **IT-02** — Filtrar los nombres vacíos al buscar campos desconocidos
- [x] **IT-03** — Actualizar el manual y `API-003`

## Observaciones

Sin pendientes documentados.
