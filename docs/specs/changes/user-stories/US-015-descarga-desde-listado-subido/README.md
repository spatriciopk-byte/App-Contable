---
id: US-015
type: user-story
status: Ready
created: 2026-11-27
updated: 2026-11-27
repositories: [App-Contable]
invest: { met: 5, partial: 1, not_met: 0, total: 6 }
dor: { met: 5, partial: 0, not_met: 0, total: 5 }
---
# US-015: Descarga de XML desde un listado del SRI subido

## Descripción

**COMO** aplicación consumidora del motor de descargas
**QUIERO** subir el listado `.txt` tal como lo descarga el SRI y que el motor obtenga los XML autorizados del web service sin abrir el portal
**PARA** seguir descargando comprobantes cuando el portal SRI en Línea no funciona pero ya tengo el listado, y para tener el consumo del SRI como un servicio granular que reutilizan los demás flujos.

## Contexto

Hoy el trabajo de descarga ([US-008](../US-008-ejecutor-real-conciliacion/README.md)) hace todo en uno: abre el portal, obtiene los listados, selecciona claves, descarga los XML y concilia. La parte posterior al listado (selección por modo, descarga por el web service con [US-007](../US-007-descarga-xml-por-clave/README.md), estado por clave y conciliación) pasa a ser un **servicio compartido en el mismo proceso** (caso de uso `DownloadFromListing`, sin HTTP interno). Lo usan por igual el endpoint nuevo `POST /v1/downloads/from-listing` y el trabajo de descarga actual, una vez obtenidos los listados del portal.

El usuario **no cambia de estructura**: sube el mismo archivo que baja del SRI (texto separado por tabulaciones, Latin-1, 12 columnas, lectura ya existente en `parse_listing` de [US-006](../US-006-listado-claves-por-tipo/README.md)). El cliente se toma de la columna `IDENTIFICACION_RECEPTOR`.

## Fuera de alcance

- Formatos distintos al listado del SRI (CSV propio, Excel, JSON de claves).
- Guardar el listado subido en disco: el usuario ya lo tiene.
- Una llamada HTTP interna del trabajo de descarga al endpoint nuevo; se comparte el caso de uso.
- Base local, Excel y PDF: [US-009](../US-009-base-local-excel-factura/README.md) y siguientes.

## Reglas de negocio

- **BR-01:** El archivo subido DEBE tener exactamente el formato que entrega el SRI; el sistema NO DEBE exigir otra estructura al usuario. → verificado por AC-001, AC-003
- **BR-02:** Un trabajo DEBE procesar un solo cliente: todas las filas con clave DEBEN compartir la misma `IDENTIFICACION_RECEPTOR`. → verificado por AC-004
- **BR-03:** La misma clave NO DEBE descargarse ni registrarse dos veces para el mismo cliente, y cada clave DEBE guardarse en el mes y con el tipo que indica ella misma (BR-02 y BR-04 de [US-008](../US-008-ejecutor-real-conciliacion/README.md)). → verificado por AC-002, AC-006

## Criterios de aceptación

- **AC-001 (Integraciones):** El sistema DEBE exponer `POST /v1/downloads/from-listing` que reciba el listado `.txt` del SRI por `multipart/form-data` junto con `download_mode` y, de forma opcional, `identification`, y DEBE exigir el token Bearer como el resto de la API.
  Casos de prueba: [TC-001](./test-cases/TC-001-subir-listado-valido-happy.md) · [TC-002](./test-cases/TC-002-subir-listado-sin-token-error.md)
- **AC-002 (Procesamiento de datos):** El sistema DEBE leer el listado con la misma lectura que el listado del portal (`parse_listing`), aceptar archivos con varios meses y tipos, y tratar cada clave según su mes y tipo; las claves repetidas y las inválidas DEBEN resolverse igual que en el trabajo de descarga actual.
  Casos de prueba: [TC-003](./test-cases/TC-003-listado-varios-meses-y-tipos-happy.md) · [TC-004](./test-cases/TC-004-listado-claves-repetidas-e-invalidas-limite.md)
- **AC-003 (Reglas de negocio):** El sistema DEBE responder `422` con el detalle del error de formato cuando el archivo no tenga las 12 columnas esperadas, no sea legible o no traiga ninguna clave, sin crear ningún trabajo.
  Casos de prueba: [TC-005](./test-cases/TC-005-listado-sin-columnas-del-sri-error.md) · [TC-006](./test-cases/TC-006-listado-vacio-o-sin-claves-limite.md)
- **AC-004 (Reglas de negocio):** El sistema DEBE tomar el cliente de la columna `IDENTIFICACION_RECEPTOR`, y DEBE responder `422` sin crear trabajo si el archivo trae más de un valor, o si `identification` se envía y no coincide con el del archivo.
  Casos de prueba: [TC-007](./test-cases/TC-007-identification-coincide-con-receptor-happy.md) · [TC-008](./test-cases/TC-008-listado-con-dos-receptores-error.md) · [TC-009](./test-cases/TC-009-identification-distinta-del-receptor-error.md)
- **AC-005 (Flujos de proceso):** El sistema DEBE responder `202` con el `job_id` y la ubicación del trabajo, DEBE ejecutarlo en segundo plano sin abrir el portal ni pedir la clave del SRI, y DEBE permitir consultarlo y cancelarlo con `GET` y `DELETE /v1/downloads/{job_id}`; con otro trabajo activo DEBE responder `409 JOB_IN_PROGRESS`.
  Casos de prueba: [TC-010](./test-cases/TC-010-descarga-sin-portal-hasta-completar-happy.md) · [TC-011](./test-cases/TC-011-subir-con-trabajo-activo-error.md) · [TC-012](./test-cases/TC-012-cancelar-trabajo-listing-happy.md)
- **AC-006 (Flujos de proceso):** El sistema DEBE aplicar `download_mode`, descargar los XML por el web service, registrar el estado de cada clave y entregar el mismo resumen de conciliación que el trabajo de descarga actual (US-008), incluida la reanudación sin duplicar.
  Casos de prueba: [TC-013](./test-cases/TC-013-reanudar-sin-duplicar-en-pending-happy.md) · [TC-014](./test-cases/TC-014-redescargar-si-falta-el-xml-limite.md) · [TC-015](./test-cases/TC-015-download-mode-desconocido-error.md)
- **AC-007 (Mantenibilidad):** El trabajo de descarga actual DEBE obtener sus XML llamando al mismo caso de uso compartido `DownloadFromListing` que usa el endpoint nuevo, sin duplicar la selección, la descarga ni la conciliación, y sin cambiar su comportamiento observable.
  Casos de prueba: [TC-016](./test-cases/TC-016-trabajo-del-portal-usa-el-servicio-compartido-happy.md)
- **AC-008 (Seguridad):** El sistema DEBE rechazar con `413` un archivo mayor al límite configurable (por defecto 5 MB), NO DEBE conservar el archivo subido y NO DEBE registrar en la bitácora el contenido del listado ni el RUC completo.
  Casos de prueba: [TC-017](./test-cases/TC-017-limite-de-tamano-exacto-limite.md) · [TC-018](./test-cases/TC-018-cuerpo-enorme-sin-token-error.md) · [TC-019](./test-cases/TC-019-archivo-no-se-conserva-ni-se-registra-happy.md)
- **AC-009 (Mantenibilidad):** El sistema DEBE actualizar en el mismo cambio el manual de la API, el contrato técnico `docs/architecture/api-descargas/` y su documentación OpenAPI con el endpoint nuevo (ADR-009).
  Casos de prueba: [TC-020](./test-cases/TC-020-documentacion-de-la-api-completa-happy.md)

## Referencias

- **Historias relacionadas:** [US-006](../US-006-listado-claves-por-tipo/README.md) (lectura del listado) · [US-007](../US-007-descarga-xml-por-clave/README.md) (descarga del XML) · [US-008](../US-008-ejecutor-real-conciliacion/README.md) (ejecutor y conciliación).
- **Contrato existente:** [API-001: trabajos de descarga](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md) · [FL-001: ciclo de vida](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md)
- **Contrato nuevo:** [API-003: descarga desde un listado subido](../../../../architecture/api-descargas/apis/API-003-descarga-desde-listado.md#post-downloads-from-listing) · [FL-001: descarga desde un listado subido](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md#descarga-desde-listado-subido)

## Observaciones

- Dependencias: [US-006](../US-006-listado-claves-por-tipo/README.md), [US-007](../US-007-descarga-xml-por-clave/README.md) y [US-008](../US-008-ejecutor-real-conciliacion/README.md) ya integradas.
- Decisiones tomadas con el usuario el 2026-11-27: servicio compartido en el mismo proceso; cliente desde `IDENTIFICACION_RECEPTOR` (un solo valor); archivos con varios meses y tipos; parámetro `download_mode`.
- Límite de tamaño por defecto de 5 MB; es un valor configurable que se puede ajustar sin cambiar la historia.
