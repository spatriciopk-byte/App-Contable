---
id: US-004
type: user-story
status: Ready
created: 2026-11-17
updated: 2026-11-17
repositories: [App-Contable]
invest: { met: 6, partial: 0, not_met: 0, total: 6 }
dor: { met: 5, partial: 0, not_met: 0, total: 5 }
requirement: ../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md
---
# US-004: Bitácora mensual del bot con capturas en errores

## Descripción

**COMO** aplicación consumidora del motor de descargas y contador
**QUIERO** que cada paso del bot quede registrado en una bitácora mensual, con captura de pantalla solo en los errores
**PARA** saber qué ocurrió en cada descarga, diagnosticar fallos del portal y demostrar la trazabilidad sin exponer credenciales.

## Contexto

Materializa FR-013 y [ADR-005](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md). Es infraestructura transversal: las historias del portal, de la descarga y del ejecutor registran sus pasos a través de ella. El estándar de [observabilidad](../../../../standards/observability.md) fija el formato de los eventos y los archivos mensuales. El bot aún no existe, por eso la historia entrega el servicio de bitácora y su puerto, listos para que los pasos reales lo usen.

## Fuera de alcance

- Los pasos concretos del portal y de la descarga: cada historia registra los suyos con este servicio.
- La interfaz para consultar la bitácora.

## Criterios de aceptación

- **AC-001 (Salidas del sistema):** La bitácora DEBE cumplir el estándar de observabilidad (`observability/CR-001` a `CR-006`): evento con fecha ISO 8601, id de ejecución, paso, estado y detalle; archivos `bitacora_AAAA-MM.log` y `.jsonl` por mes; retención de 12 meses. ← SRS-001 AC-013
- **AC-002 (Mantenibilidad):** El código de `src/` NO DEBE usar `print()` fuera de la capa de interfaces (`observability/CR-007`). ← SRS-001 AC-025
- **AC-003 (Seguridad):** La bitácora NO DEBE registrar la clave del SRI ni el token, y DEBE mostrar el RUC con ocultamiento parcial. ← SRS-001 NFR-004 (AC-018)
- **AC-004 (Flujos de proceso):** La bitácora DEBE tomar una captura de pantalla solo cuando registra un evento con estado `ERROR`, y DEBE escribir siempre el evento de fin de ejecución (`EXITOSO`, `FALLIDO` o `INTERRUMPIDO`), también ante una cancelación o la parada del servidor. ← SRS-001 FR-013, AC-026
- **AC-005 (Mantenibilidad):** El registro DEBE exponerse mediante un puerto inyectable, para que los casos de uso y los adaptadores lo usen sin conocer el archivo ni el formato. ← ADR-007

## Referencias

- **Requerimiento:** [SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- **Decisión:** [ADR-005: Bitácora mensual](../../../../adr/ADR-005-bitacora-trazabilidad-bot.md)
- **Estándar:** [Observabilidad](../../../../standards/observability.md)

## Observaciones

- Dependencia: [US-003](../US-003-cancelar-reintentar-trabajos/README.md) (cancelación y parada, ya implementada) para registrar el fin `INTERRUMPIDO`.
- El campo `RUC` parcial usa el ocultamiento ya definido en el dominio (`mask_identification`).
