# MD-001: Solicitud de descarga

DTO de transporte: cuerpo JSON de [`POST /v1/downloads`](../apis/API-001-trabajos-descarga.md#post-downloads) con los
datos de un cliente para crear un [trabajo de descarga](MD-002-trabajo-descarga.md) (FR-001 y BR-03 de
[SRS-001](../../../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md)). No se persiste:
vive solo en memoria mientras se valida y se crea el trabajo; `sri_password` nunca se guarda (NFR-004).

## Campos

| Campo | Tipo | Requerido | Descripción | Validaciones / restricciones |
| ----- | ---- | --------- | ----------- | ---------------------------- |
| identification | string | Sí | Identificación del cliente con la que se inicia sesión en SRI en Línea: cédula o RUC | Solo dígitos. Cédula: 10 dígitos y dígito verificador módulo 10 válido. RUC: 13 dígitos terminados en `001` y dígito verificador válido según el tipo de contribuyente (persona natural, sociedad privada o sociedad pública). Cualquier otro valor → `422` `INVALID_PARAMETERS` |
| sri_password | string (secreto) | Sí | Clave del SRI del cliente para iniciar sesión en el portal | No vacía. Solo en memoria durante el trabajo: no se escribe en disco, bitácora, base local, Excel, logs, mensajes de error ni respuestas (NFR-004) |
| date_from | string (date, `YYYY-MM-DD`) | Sí | Primer día de emisión del rango solicitado (inclusive) | Formato `^\d{4}-\d{2}-\d{2}$` y fecha existente en el calendario (p. ej. `2026-02-30` se rechaza); ≤ `date_to`; no posterior a hoy |
| date_to | string (date, `YYYY-MM-DD`) | Sí | Último día de emisión del rango solicitado (inclusive) | Mismo formato y existencia en el calendario; ≥ `date_from`; su mes no puede ser posterior al mes en curso. Si cae en el mes en curso y es posterior a hoy, **se recorta a hoy** (no es error). El rango abarca como máximo 12 meses (BR-03; ver [Reglas del período](#reglas-del-período)) |
| voucher_types | string[] | Sí | Códigos de tipo de comprobante a descargar | Al menos un elemento; sin duplicados; cada elemento ∈ `01` (factura), `03` (liquidación de compra), `04` (nota de crédito), `05` (nota de débito), `06` (guía de remisión), `07` (comprobante de retención). **Sin valor por defecto:** ausente, `null` o `[]` → `422` `INVALID_PARAMETERS` |
| download_mode | enum | No | Qué claves del listado consulta el trabajo en el web service (FR-026; ver [Modos de descarga](#modos-de-descarga)) | `PENDING` \| `FAILED_ONLY` \| `ALL`. Ausente o `null` → `PENDING`. Cualquier otro valor (incluidas minúsculas o cadena vacía) → `422` `INVALID_PARAMETERS` |

```json
{
  "identification": "1790012345001",
  "sri_password": "********",
  "date_from": "2026-01-01",
  "date_to": "2026-11-30",
  "voucher_types": ["01", "04", "07"],
  "download_mode": "PENDING"
}
```

Con hoy = `2026-11-16`, esta solicitud es válida y crea un trabajo con rango efectivo `2026-01-01` a `2026-11-16`
(`date_to` recortado al día actual).

## Reglas del período

«Hoy» y el «mes en curso» se calculan con la fecha y la zona horaria local del equipo, **al recibir la petición**.
Las reglas se evalúan en este orden y la primera que falla responde `422` `INVALID_PARAMETERS`:

1. `date_from` y `date_to` tienen formato `YYYY-MM-DD` y existen en el calendario.
2. `date_from` ≤ `date_to`.
3. `date_from` ≤ hoy.
4. El mes de `date_to` no es posterior al mes en curso (un mes futuro se rechaza; no se recorta).
5. El rango abarca como máximo 12 meses calendario, contando el mes de `date_from` y el de `date_to` inclusive
   (p. ej. `2026-01-01` a `2026-12-31` es válido; `2025-11-15` a `2026-11-14` abarca 13 meses y se rechaza).

Si todas se cumplen, se fija el **rango efectivo** del trabajo ([MD-002](MD-002-trabajo-descarga.md)):
`effective_date_from = date_from` y `effective_date_to = min(date_to, hoy)`. El recorte solo puede ocurrir cuando
`date_to` cae en el mes en curso, porque un mes posterior ya se rechazó en la regla 4.

| `date_from` | `date_to` | Hoy = `2026-11-16` |
| ----------- | --------- | ------------------ |
| `2026-11-01` | `2026-11-30` | Válida; rango efectivo `2026-11-01` a `2026-11-16` |
| `2026-03-10` | `2026-03-12` | Válida; algunos días de un mes, sin recorte |
| `2026-11-17` | `2026-11-30` | `422`: `date_from` posterior a hoy |
| `2026-10-01` | `2026-12-31` | `422`: el mes de `date_to` es futuro |
| `2026-02-01` | `2026-01-31` | `422`: `date_from` posterior a `date_to` |
| `2026-02-30` | `2026-03-31` | `422`: fecha inexistente |

## Modos de descarga

Semántica de `download_mode` (sección 1.3 «Modos de descarga» y FR-026 del SRS-001; AC-016 y AC-017 de US-002).
En todos los modos el bot obtiene igualmente los listados del rango efectivo y los tipos pedidos; el modo solo decide
qué claves válidas se consultan en el web service:

| Modo | Claves que consulta el trabajo | Efecto en archivos y base local |
| ---- | ------------------------------ | ------------------------------- |
| `PENDING` (por defecto) | Las válidas sin estado o en `FALTANTE` (FR-005, FR-011) | Guarda solo lo nuevo; reanuda por clave |
| `FAILED_ONLY` | Solo las que ya están en `FALTANTE` o `NO_AUTORIZADO`; no consulta las nuevas ni las `DESCARGADO` | Actualiza el estado de esas claves y, si pasan a `DESCARGADO`, guarda su XML y PDF |
| `ALL` | Todas las válidas del listado, sin importar su estado previo (`DESCARGADO`, `NO_AUTORIZADO`, `FALTANTE` o sin estado) | Vuelve a guardar XML y PDF, regenera la base local y el Excel del mes sin duplicar comprobantes (BR-02). Pensado para la carga inicial de un usuario nuevo o para repoblar datos |

Las claves `INVÁLIDA` no se consultan en ningún modo. El límite de 12 meses por trabajo se mantiene en todos los
modos: para cargar más de 12 meses, la aplicación consumidora encadena trabajos, uno a la vez. El modo llega al caso de
uso a través del puerto de ejecución (AC-017 de US-002); su implementación se entrega en las historias de descarga
real.

## Carpetas de salida y de logs (fuera de la solicitud)

La carpeta de destino de los archivos (`<destino>`) y la de logs **no** forman parte de este modelo: se configuran
**al arrancar el servidor**, con variable de entorno o argumento (sección 1.3 del SRS-001,
[ADR-006](../../../adr/ADR-006-api-http-local-fastapi.md)). Un campo `output_dir` (u otro desconocido) en el cuerpo
se rechaza con `422` `INVALID_PARAMETERS`.

| Carpeta | Valor por defecto | Contenido |
| ------- | ----------------- | --------- |
| `<destino>` | `Documentos\AppContable` del usuario de Windows | Archivos descargados, según la estructura de abajo (sección 9.1 del SRS-001) |
| Logs del bot | `%LOCALAPPDATA%\AppContable\logs\` | Bitácora mensual y capturas de error según [ADR-005](../../../adr/ADR-005-bitacora-trazabilidad-bot.md) |

Al arrancar, el servidor intenta crear ambas carpetas si no existen; si no puede crear o escribir en alguna, **no
arranca** y termina con un mensaje en español (AC-013 de
[US-002](../../../specs/changes/user-stories/US-002-crear-consultar-trabajos-descarga/README.md); ver
[FL-001](../flows/FL-001-ciclo-vida-trabajo.md#arranque-del-servidor)).

Estructura de salida por cliente y **mes de emisión** del comprobante (BR-04):

```
<destino>\<identificación>\<AAAA-MM>\
├── listados\                                    reportes .txt originales del portal (FR-003)
├── xml\<clave>.xml                              XML autorizado (FR-006)
├── pdf\<clave>.pdf                              RIDE (FR-008)
└── comprobantes_<identificación>_<AAAA-MM>.xlsx Excel del mes (FR-009)
```

## Notas

- Los valores de ejemplo son ficticios (identificación inventada, clave enmascarada); nunca usar datos reales de contribuyentes (LOPDP).
- Toda validación de este modelo ocurre **antes** de crear el trabajo y de abrir el navegador: un dato inválido responde `422` `INVALID_PARAMETERS` y no se crea ningún trabajo (FR-001, AC-002 a AC-004 y AC-016 de US-002).
- Los campos desconocidos se rechazan con `422`, para que un error de escritura (p. ej. `sri_pasword`) o un campo retirado (`output_dir`, `period_from`, `period_to`) no pase inadvertido.
- El mensaje de un `422` nombra el campo y la regla incumplida en español, pero **nunca repite el valor recibido** (en particular `sri_password` e `identification` completa): ver [MD-006](MD-006-error-api.md).
- `identification` queda en el [trabajo de descarga](MD-002-trabajo-descarga.md) (en memoria) porque el reintento ([`POST /v1/downloads/{job_id}/retry`](../apis/API-001-trabajos-descarga.md#post-downloads-job-id-retry)) la necesita; `sri_password` se descarta al terminar el trabajo.
- Un mes completo, varios meses o algunos días de un mes se expresan con el mismo par de fechas. Las fechas se interpretan por **fecha de emisión** del comprobante (BR-04); el bot recorre el rango efectivo mes a mes y día a día, sin pasar del día actual (FR-003).
