---
id: WI-005
type: work-item
status: Ready
kind: optimization
repository: App-Contable
assignee: "Patricio"
---
# WI-005: Listados día por día cuando el rango de un mes es parcial

## Descripción

Hoy el caso de uso que obtiene los listados pide siempre el mes completo («Todos» en el selector de día del portal), aunque el contador haya pedido un rango parcial (por ejemplo del 1 al 14). El resto del mes se descarga igualmente y se informa aparte como «fuera de rango».

El comportamiento esperado es que «Todos» se use solo cuando de verdad significa todos los días del mes que interesan; si el rango es parcial, el listado se obtiene día por día, solo para los días pedidos.

## Fuera de alcance

- Cambiar el formato del listado en disco ni el puerto `ListingStore`.
- Cambiar la descarga de los XML ni el cálculo del período efectivo (recorte a hoy), que ya llega resuelto al caso de uso.
- Concurrencia entre consultas diarias: se hacen en secuencia, como las mensuales.

## Reglas de negocio

- **BR-01:** Por cada mes del período, el sistema DEBE pedir «Todos» (una sola consulta) cuando el rango cubre el mes entero. → verificado por AC-001
- **BR-02:** El sistema DEBE pedir «Todos» cuando el rango termina en el día actual, porque el SRI aún no ha generado los días posteriores. → verificado por AC-002
- **BR-03:** En cualquier otro caso (rango parcial) el sistema DEBE consultar cada día del rango, uno por uno, desde el día inicial hasta el día final de ese mes. → verificado por AC-003, AC-004
- **BR-04:** Las consultas diarias de un mismo tipo y mes DEBEN conservarse como un solo listado, con un único encabezado. → verificado por AC-005

## Dependencias

- `FetchVoucherListings` (`application/use_cases/fetch_voucher_listings.py`) — decide qué días consultar.
- `ListingFetcher.fetch(..., day)` — el puerto y el adaptador de Playwright ya aceptan el día (`None` = «Todos»); no cambian.
- `domain/voucher_listing.py` — recibe la función que une listados.

## Referencias

- **Arquitectura:** [ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md) — reutilizar y no duplicar lógica.

## Criterios de aceptación

Mes entero = del día 1 al último día del mes. «Hoy» es la fecha que entrega el reloj inyectado.

- **AC-001 (Reglas de negocio):** Si el rango cubre un mes entero, el sistema DEBE consultar ese mes una sola vez con día «Todos» (`None`).
- **AC-002 (Reglas de negocio):** Si el rango termina hoy (aunque hoy no sea fin de mes), el sistema DEBE consultar el último mes con «Todos». Ejemplo: hoy 27 y rango del 1 al 27 → una consulta «Todos».
- **AC-003 (Reglas de negocio):** Si el rango del mes es parcial y no termina hoy, el sistema DEBE consultar los días uno por uno. Ejemplo: del 1 al 14 → días 1, 2, …, 14; del 1 al 26 con hoy 27 → días 1 … 26.
- **AC-004 (Reglas de negocio):** Si el rango parcial empieza después del día 1 y no termina hoy, el sistema DEBE consultar desde el día inicial hasta el final. Ejemplo: del 5 al 14 → días 5 … 14. En un período de varios meses, los meses intermedios DEBEN consultarse con «Todos», el primero desde el día inicial y el último hasta el día final.
- **AC-005 (Procesamiento de datos):** Las respuestas diarias de un tipo y mes DEBEN unirse en un solo listado (un encabezado, las filas de todos los días) y guardarse una vez con `ListingStore.save`, de modo que el formato en disco no cambia.
- **AC-006 (Procesamiento de datos):** Un día sin comprobantes (respuesta vacía) NO DEBE producir error ni alterar el resultado; si todos los días del mes están vacíos, el mes se registra con 0 filas y sin archivo guardado.
- **AC-007 (Fiabilidad):** Si se activa la señal de cancelación entre consultas diarias, el sistema DEBE detenerse y devolver lo obtenido hasta ese momento.
- **AC-008 (Mantenibilidad):** El sistema NO DEBE usar cadenas por tipo de comprobante para decidir los días; la regla es la misma para todos los tipos.

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── application/use_cases/
│   │   └── ~ fetch_voucher_listings.py   # calcula los días por mes y une las respuestas diarias
│   └── domain/
│       └── ~ voucher_listing.py          # + merge_listings: une listados con un solo encabezado
└── tests/unit/
    ├── ~ test_fetch_voucher_listings.py  # casos de mes entero, hasta hoy, parcial, borde de hoy
    └── ~ test_voucher_listing.py         # unión de listados (si existe el archivo; si no, se crea)
```

## Plan de implementación

- [x] **IT-01** — Añadir `merge_listings` al dominio
  Une varios listados en bytes con un solo encabezado, ignorando respuestas vacías; verifica que los encabezados coincidan.
- [x] **IT-02** — Calcular los días a consultar por mes
  Función pura que, dado el mes, `date_from`, `date_to` y hoy, devuelve «Todos» (`None`) o la lista de días según BR-01 a BR-03.
- [x] **IT-03** — Usar el cálculo en `FetchVoucherListings.execute`
  Consultar según el resultado, unir las respuestas del mes, guardar un solo listado por tipo y mes, y respetar la cancelación entre consultas.
- [x] **IT-04** — Pruebas unitarias
  Casos: mes entero, rango que termina hoy, rango parcial 1–14, parcial 5–14, varios meses, día vacío, cancelación, borde de hoy día 1.
- [x] **IT-05** — Actualizar la docstring del módulo y verificar calidad
  Pruebas, Ruff, mypy y `scripts\arch\verify.py` en verde.
