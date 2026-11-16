---
id: US-003
type: user-story
status: Ready
created: 2026-11-16
updated: 2026-11-16
repositories: [App-Contable]
invest: { met: 6, partial: 0, not_met: 0, total: 6 }
dor: { met: 5, partial: 0, not_met: 0, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-003: Cancelar y reintentar trabajos de descarga

## Descripción

**COMO** aplicación consumidora del motor de descargas
**QUIERO** cancelar un trabajo en curso y reintentar solo las claves que quedaron faltantes
**PARA** detener una descarga que ya no necesito y completar los comprobantes que no llegaron sin repetir lo ya descargado.

## Contexto

Reemplaza la interrupción con Ctrl+C y la pregunta de reintento por consola del diseño original
(FR-017 y FR-010 del SRS-001). El reintento consulta solo el web service público del SRI sobre las claves
`FALTANTE`, por lo que no requiere iniciar sesión en el portal ni volver a enviar la clave del SRI.
Depende de [US-002](../US-002-crear-consultar-trabajos-descarga/README.md) (ciclo de vida del trabajo).

## Fuera de alcance

- La descarga real de comprobantes y su reanudación por clave: historias posteriores del SRS-001.
- Reintentar claves en estados definitivos (`DESCARGADO`, `NO_AUTORIZADO`, `INVÁLIDA`).

## Reglas de negocio

- **BR-02:** La misma clave de acceso NO DEBE descargarse ni registrarse dos veces para el mismo cliente → verificado por AC-005
- **BR-06:** Solo las claves en `FALTANTE` PUEDEN reintentarse; las claves en `DESCARGADO`, `NO_AUTORIZADO` o `INVÁLIDA` NO DEBEN volver a consultarse → verificado por AC-005

## Criterios de aceptación

- **AC-001 (Casos de uso):** `DELETE /v1/downloads/{job_id}` sobre un trabajo en curso DEBE dejarlo en estado `CANCELLED`, conservar el estado de las claves ya procesadas y liberar los recursos que use (el navegador, si estaba abierto). ← SRS-001 AC-032
- **AC-002 (Casos de uso):** `DELETE` sobre un trabajo ya terminado DEBE responder `409` con `JOB_ALREADY_FINISHED`, y sobre un `job_id` inexistente `404` con `JOB_NOT_FOUND`. ← SRS-001 AC-032
- **AC-003 (Flujos de proceso):** Al detener el servidor con un trabajo en curso, el sistema DEBE terminarlo como interrumpido conservando el estado de las claves ya procesadas. ← SRS-001 AC-023
- **AC-004 (Casos de uso):** `POST /v1/downloads/{job_id}/retry` sobre un trabajo terminado con claves `FALTANTE` DEBE responder `202` con el `job_id` de un trabajo nuevo. ← SRS-001 AC-033
- **AC-005 (Reglas de negocio):** El trabajo de reintento DEBE consultar en el web service solo las claves `FALTANTE` (0 consultas para `DESCARGADO`, `NO_AUTORIZADO` o `INVÁLIDA`). ← SRS-001 AC-010, AC-033
- **AC-006 (Seguridad):** El reintento NO DEBE iniciar sesión en el portal ni requerir ni almacenar la clave del SRI. ← SRS-001 AC-033
- **AC-007 (Casos de uso):** `POST .../retry` sobre un trabajo sin claves `FALTANTE` DEBE responder `409` con `JOB_NOT_RETRYABLE`; sobre un `job_id` inexistente, `404` con `JOB_NOT_FOUND`; y con otro trabajo en curso, `409` con `JOB_IN_PROGRESS`. ← SRS-001 AC-033
- **AC-008 (Mantenibilidad):** La cancelación DEBE solicitarse mediante el puerto de ejecución definido en [US-002](../US-002-crear-consultar-trabajos-descarga/README.md), para que cada ejecutor real la atienda sin modificar el endpoint. ← ADR-007

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **Documentación técnica:** [API-001: cancelar trabajo](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#delete-downloads-job-id) · [API-001: reintentar claves faltantes](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#post-downloads-job-id-retry) · [FL-001: Ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md) · [DG-001: Estados del trabajo](../../../../architecture/api-descargas/diagrams/DG-001-estados-trabajo.md)
- **Decisiones y estándares:** [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md) · [ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) · [estándares de API](../../../../standards/api.md)
- **Historia previa:** [US-002: Crear y consultar trabajos de descarga](../US-002-crear-consultar-trabajos-descarga/README.md)

## Observaciones

- Propuestas del contrato por confirmar al planificar: `DELETE` responde `200` solo cuando el trabajo ya se detuvo; el reintento se permite sobre cualquier trabajo terminado con faltantes y, si el trabajo aún no terminó, responde `409` `JOB_IN_PROGRESS`.
- El reintento crea un trabajo nuevo (con su propio `job_id`) y no reabre el trabajo original.
