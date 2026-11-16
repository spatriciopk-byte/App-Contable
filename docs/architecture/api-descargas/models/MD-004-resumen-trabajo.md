# MD-004: Resumen del trabajo

Proyección en memoria de la conciliación de un [trabajo de descarga](MD-002-trabajo-descarga.md) al terminar:
totales por estado de clave, claves no descargadas con su motivo y rutas de salida (FR-010, FR-012, FR-015, FR-020
del [SRS-001](../../../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md)). Se devuelve en
el campo `summary` del trabajo cuando su estado es terminal.

## Campos

| Campo | Tipo | Requerido | Descripción | Validaciones / restricciones |
| ----- | ---- | --------- | ----------- | ---------------------------- |
| totals | objeto (ver tabla `totals`) | Sí | Conteo de claves por estado final | Sobre todas las claves de los listados del rango efectivo y los tipos pedidos (en un `RETRY`, sobre las claves reintentadas) |
| not_downloaded | [MD-005](MD-005-clave-no-descargada.md)[] | Sí | Claves que no quedaron en `DESCARGADO`, con su estado, motivo y mensaje del SRI (1—N) | Una entrada por clave en `NOT_AUTHORIZED`, `MISSING` o `INVALID`; lista vacía si no hay ninguna |
| outputs | objeto[] (ver tabla `outputs`) | Sí | Rutas de salida por mes de emisión con archivos generados | Una entrada por mes; lista vacía si no se generó nada |

**`totals`**

| Campo | Tipo | Requerido | Descripción | Validaciones / restricciones |
| ----- | ---- | --------- | ----------- | ---------------------------- |
| listed | integer | Sí | Claves distintas en los listados (válidas + inválidas) | ≥ 0; = `valid` + `invalid` |
| invalid | integer | Sí | Claves en estado `INVÁLIDA` | ≥ 0 |
| valid | integer | Sí | Claves válidas | ≥ 0; = `downloaded` + `not_authorized` + `missing` cuando el trabajo es `COMPLETED` (NFR-002) |
| downloaded | integer | Sí | Claves válidas en `DESCARGADO` (incluidas las descargadas en ejecuciones anteriores) | ≥ 0 |
| not_authorized | integer | Sí | Claves válidas en `NO_AUTORIZADO` | ≥ 0 |
| missing | integer | Sí | Claves válidas en `FALTANTE` | ≥ 0; > 0 ⇔ `outcome = COMPLETED_WITH_MISSING` en un trabajo `COMPLETED` |
| outside_requested_period | integer | Sí | Claves cuyo mes de emisión cae fuera del rango pedido (BR-04) | ≥ 0; ya contadas también en su estado |

**`outputs`**

| Campo | Tipo | Requerido | Descripción | Validaciones / restricciones |
| ----- | ---- | --------- | ----------- | ---------------------------- |
| month | string (`YYYY-MM`) | Sí | Mes de emisión | — |
| directory | string (ruta absoluta) | Sí | Carpeta del mes: `<destino>\<identificación>\<AAAA-MM>\`, con `<destino>` configurado al arrancar el servidor ([MD-001](MD-001-solicitud-descarga.md#carpetas-de-salida-y-de-logs-fuera-de-la-solicitud)) | Contiene `listados\`, `xml\`, `pdf\`. Ruta absoluta con la identificación completa (decisión del usuario; excepción del estándar [`api/sin-secretos-en-logs`](../../../standards/api.md)) |
| excel_file | string (ruta absoluta) \| null | Sí | Excel del mes efectivamente escrito | `comprobantes_<identificación>_<AAAA-MM>.xlsx`, o `…_<HHMMSS>.xlsx` si el original estaba bloqueado (FR-015); `null` si no se llegó a generar |

```json
{
  "totals": {
    "listed": 415, "invalid": 1, "valid": 414,
    "downloaded": 410, "not_authorized": 1, "missing": 3, "outside_requested_period": 2
  },
  "not_downloaded": [
    {
      "access_key": "0103202601179001234500110010010000012341234567811",
      "voucher_type": "01",
      "issue_date": "2026-03-01",
      "status": "MISSING",
      "reason": "RETRIES_EXHAUSTED",
      "sri_message": null,
      "attempts": 7
    }
  ],
  "outputs": [
    {
      "month": "2026-03",
      "directory": "C:\\Users\\contador\\Documents\\AppContable\\1790012345001\\2026-03",
      "excel_file": "C:\\Users\\contador\\Documents\\AppContable\\1790012345001\\2026-03\\comprobantes_1790012345001_2026-03.xlsx"
    }
  ]
}
```

## Relaciones de Resumen del trabajo

```mermaid
erDiagram
  Resumen ||--o{ ClaveNoDescargada : lista
```

- 1—N `Clave no descargada` ([MD-005](MD-005-clave-no-descargada.md)) vía `not_downloaded` — parte del resumen; sin ciclo de vida propio.

## Notas

- Los totales cuadran con la hoja Resumen del Excel de cada mes (sección 9.1 del SRS-001), pero el resumen del trabajo agrega todos los meses del rango y no desglosa por tipo.
- En un trabajo `FAILED` o `CANCELLED` el resumen refleja lo procesado hasta la detención; las claves aún sin estado no se cuentan en `downloaded`, `not_authorized` ni `missing`, por lo que la igualdad de NFR-002 solo se exige en `COMPLETED`.
- Valores de ejemplo ficticios (clave de acceso e identificación inventadas).
