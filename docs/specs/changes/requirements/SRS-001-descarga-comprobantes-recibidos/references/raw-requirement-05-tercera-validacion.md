# Vuelta 5 — Resolución de la tercera validación externa (Ola 3)

> Registro de procedencia. Fecha: 2026-11-13. Fuente: Patricio (dueño del producto).

Tercera revisión sin contexto: 0 alta, 4 media, 6 baja.

| Tema | Decisión |
|---|---|
| Formato del listado `.txt` y filtros del portal | **Hacer el laboratorio del portal (LAB-002) antes de cerrar el SRS** (decisión explícita del usuario). El SRS queda en Draft hasta entonces. |
| Resto (aprobado en bloque) | Detalle IVA con todas las tarifas (0 %, no objeto y exento incluidas) y notas de crédito en negativo; claves emitidas fuera del rango pedido se descargan, se guardan en su mes y cuentan como «fuera del rango pedido»; `FUERA_DE_RANGO` = respuesta `RECHAZADA` con mensaje 80; claves inválidas en el Excel del mes del listado con «-» en Tipo/Fecha si no se pueden leer; el XML guardado es la autorización completa con el comprobante dentro; tiempo de espera de 30 s por consulta; criterios ordenados por número; rango de meses en formato `MM/AAAA`. |
