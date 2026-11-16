---
id: TK-002
type: task
status: Ready
story: ./README.md
repository: App-Contable
assignee: "Patricio"
---
# TK-002: Validación de la solicitud: identificación, período, tipos y modo

## Descripción

Implementar en el dominio la validación de la solicitud de descarga: identificación (cédula de 10 dígitos y RUC de 13 terminados en `001`, con su dígito verificador), fechas `AAAA-MM-DD` existentes, `date_from` no posterior a `date_to` ni a hoy, máximo de 12 meses calendario, recorte de `date_to` al día actual dentro del mes actual (mes futuro rechazado), tipos de comprobante obligatorios sin duplicados y `download_mode` (`PENDING` por defecto). Devuelve la solicitud validada con el rango efectivo o la lista de razones del rechazo.

## Dependencias

- `datetime.date` y `enum.StrEnum` — fechas y tipos de comprobante, sin librerías de terceros.
- Puerto `Clock` (TK-001) — fecha de hoy inyectada.
- Reglas oficiales de dígito verificador del SRI — módulo 10 para cédula y RUC de persona natural, módulo 11 para sociedades privadas y públicas.
- Códigos de tipo de comprobante `01`, `03`, `04`, `05`, `06` y `07` — catálogo de la sección 1.3 del SRS.

## Referencias

- **Arquitectura:** [ADR-002: Arquitectura hexagonal](../../../../adr/ADR-002-arquitectura-hexagonal.md) · [ADR-007: Reutilización y extensibilidad](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md)
- **Documentación técnica:** [MD-001: Solicitud de descarga](../../../../architecture/api-descargas/models/MD-001-solicitud-descarga.md) · [API-001: crear trabajo](../../../../architecture/api-descargas/apis/API-001-trabajos-descarga.md#post-downloads)
- **Estándares:** [Estándares de arquitectura](../../../../standards/architecture.md) · [Estándares de estilo de código](../../../../standards/coding-style.md) · [Estándares de pruebas](../../../../standards/testing.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/domain/
│   ├── + voucher_type.py                     # VoucherType con los seis códigos
│   ├── + identification.py                   # validación de cédula y RUC con dígito verificador
│   ├── + download_period.py                  # resolución del rango efectivo y límite de 12 meses
│   └── + download_request.py                 # DownloadRequest validada y DownloadMode
└── tests/unit/
    ├── + test_identification.py              # cédula y los tres tipos de RUC
    ├── + test_download_period.py              # recorte a hoy, mes futuro, 12 meses
    └── + test_download_request.py             # tipos obligatorios y modo
```

## Plan de implementación

- [ ] **IT-01** — Implementar la validación de cédula (10 dígitos, módulo 10) y de RUC (13 dígitos terminados en `001`, según persona natural, sociedad privada o pública).
  Usar números sintéticos en las pruebas, nunca identificaciones reales.
- [ ] **IT-02** — Definir `VoucherType` con los seis códigos y rechazar códigos desconocidos.
- [ ] **IT-03** — Implementar la resolución del período: formato y existencia en el calendario, orden de fechas, `date_from` no posterior a hoy, máximo de 12 meses calendario inclusive.
  Orden y casos de la sección «Reglas del período» de MD-001.
- [ ] **IT-04** — Recortar `date_to` a hoy cuando cae en el mes actual y rechazar un mes futuro; devolver el rango efectivo.
- [ ] **IT-05** — Validar `voucher_types` (al menos uno, sin duplicados, sin valor por defecto) y `download_mode` (`PENDING`, `FAILED_ONLY`, `ALL`).
  Distinguir mayúsculas; cualquier otro valor se rechaza.
- [ ] **IT-06** — Reunir todas las razones de rechazo en un error de dominio `InvalidDownloadRequestError`.
  La interfaz lo traducirá a `422 INVALID_PARAMETERS`.
- [ ] **IT-07** — Escribir pruebas unitarias parametrizadas de cada regla y de cada rechazo.
