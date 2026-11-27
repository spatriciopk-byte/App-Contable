---
id: TK-003
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-003: Caso de uso CreateDownloadFromListing

## Descripción

Crear el caso de uso que recibe los bytes del listado del SRI y el modo de descarga, lo lee con la misma lectura del listado del portal, obtiene el cliente de `IDENTIFICACION_RECEPTOR` y, si todo es válido, crea el trabajo `LISTING` en cola y lo programa. Rechaza antes de crear nada un formato inválido, un listado sin claves, más de un cliente o una `identification` que no coincide con la del archivo. Aplica la regla de un solo trabajo activo.

## Dependencias

- `parse_listing` y `ListingFormatError` ([`voucher_listing.py`](../../../../../src/sri_descargas/domain/voucher_listing.py)) — lectura del listado; se amplía con una función hermana que devuelve los receptores del archivo reutilizando la validación del encabezado.
- `DownloadJob` y `JobKind.LISTING` (TK-002) — trabajo a crear.
- `JobRepository.register_if_idle`, `JobScheduler`, `Clock` — registro del trabajo único activo y su programación, como en `RetryMissingKeys`.
- `validate_identification` ([`identification.py`](../../../../../src/sri_descargas/domain/identification.py)) — validación del cliente.
- `DownloadMode` y `ErrorCode` — modo y códigos de error de la petición.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Contrato:** [API-001: trabajos de descarga](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md) · [MD-006: Error de la API](../../../../architecture/api-descargas/models/MD-006-error-api.md)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de seguridad](../../../../standards/security.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── domain/
│   │   ├── ~ voucher_listing.py                # receptores del listado
│   │   ├── ~ job_errors.py                     # errores de petición del listado
│   │   └── enums/~ error_code_enum.py          # códigos de error nuevos (formato, sin claves, receptores)
│   └── application/use_cases/
│       └── + create_download_from_listing.py   # CreateDownloadFromListing
└── tests/unit/
    ├── ~ test_voucher_listing.py               # lectura de receptores
    └── + test_create_download_from_listing.py  # casos válidos y rechazos
```

## Plan de implementación

- [x] **IT-01** — Añadir en `voucher_listing.py` una función que devuelve el conjunto de `IDENTIFICACION_RECEPTOR` de las filas con clave, validando el encabezado con la misma lógica de `parse_listing`.
- [x] **IT-02** — Definir los errores de la petición y sus `ErrorCode` para formato inválido, listado sin claves, varios clientes e `identification` que no coincide.
- [x] **IT-03** — Crear `CreateDownloadFromListing`, que lee el listado, valida el cliente y arma el trabajo con las claves válidas e inválidas, el modo y el rango de fechas derivado de las fechas de emisión de las claves.
- [x] **IT-04** — Registrar el trabajo con la regla de un solo activo (`JobInProgressError` con su avance) y programarlo; sin guardar la clave del SRI.
- [x] **IT-05** — Escribir pruebas unitarias con listados ficticios: válido con varios meses y tipos, claves repetidas e inválidas, sin claves, encabezado distinto, varios receptores, `identification` que no coincide y trabajo ya activo.

## Observaciones

Sin pendientes documentados.
