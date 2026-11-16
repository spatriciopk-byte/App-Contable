# MD-005: Clave no descargada

Proyección de una clave de acceso que no llegó a `DESCARGADO`, con su estado final, motivo y el mensaje del SRI
(FR-010, FR-014, FR-020 del
[SRS-001](../../../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md)). Se devuelve como
elemento de `summary.not_downloaded` ([MD-004](MD-004-resumen-trabajo.md)); el dato de origen es el estado por clave
de la base local.

## Campos

| Campo | Tipo | Requerido | Descripción | Validaciones / restricciones |
| ----- | ---- | --------- | ----------- | ---------------------------- |
| access_key | string | Sí | Clave de acceso tal como vino en el listado | 49 dígitos si es válida; si `status = INVALID`, el texto leído del listado |
| voucher_type | string \| null | Sí | Código de tipo de comprobante (dígitos 9–10 de la clave) | ∈ `01`, `03`, `04`, `05`, `06`, `07`; `null` si la clave inválida no permite leerlo |
| issue_date | date (ISO 8601) \| null | Sí | Fecha de emisión (dígitos 1–8 de la clave) | `null` si la clave inválida no permite leerla |
| status | enum | Sí | Estado final de la clave | `NOT_AUTHORIZED` (`NO_AUTORIZADO`) \| `MISSING` (`FALTANTE`) \| `INVALID` (`INVÁLIDA`) |
| reason | string \| null | Sí | Motivo del estado | Si `status = MISSING`: `NOT_FOUND` (`NO_ENCONTRADO`) \| `RETRIES_EXHAUSTED` (`RED_AGOTADA`) \| `DATE_OUT_OF_RANGE` (`FUERA_DE_RANGO`) \| `INVALID_XML` (`XML_INVALIDO`). Si `status = NOT_AUTHORIZED`: el estado literal devuelto por el SRI (p. ej. `RECHAZADA`, `NO AUTORIZADO`). Si `status = INVALID`: `null` |
| sri_message | objeto \| null | Sí | Mensaje que devolvió el SRI | `{ "identifier": string, "message": string, "additional_info": string \| null }`, textos literales del SRI; `null` si el SRI no respondió (p. ej. `RETRIES_EXHAUSTED`) o la clave es `INVALID` |
| attempts | integer | Sí | Consultas hechas al web service para esta clave (acumuladas) | ≥ 0; 0 si `status = INVALID` |

```json
{
  "access_key": "1502201201179001234500120010010000004561234567817",
  "voucher_type": "01",
  "issue_date": "2012-02-15",
  "status": "MISSING",
  "reason": "DATE_OUT_OF_RANGE",
  "sri_message": {
    "identifier": "80",
    "message": "FECHA DE EMISION FUERA DEL RANGO PERMITIDO",
    "additional_info": null
  },
  "attempts": 1
}
```

## Notas

- Solo `MISSING` es reintentable ([`POST /v1/downloads/{job_id}/retry`](../apis/API-001-trabajos-descarga.md#post-downloads-job-id-retry)); `NOT_AUTHORIZED` e `INVALID` son definitivos.
- Los códigos de la API van en inglés (sección 2.3 del SRS-001); entre paréntesis, el estado o motivo equivalente del SRS, que es el que siguen mostrando el Excel (hoja No descargados) y la bitácora.
- El texto del mensaje 80 del ejemplo es ilustrativo: el literal exacto está por confirmar en LAB-001 (Observaciones del SRS-001).
