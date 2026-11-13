# Vuelta 3 — Resolución de la segunda validación externa (Ola 3)

> Registro de procedencia. Fecha: 2026-11-13. Fuente: Patricio (dueño del producto).

La segunda revisión sin contexto no encontró hallazgos de prioridad alta (6 media, 4 baja). Decisiones:

| Tema | Decisión |
|---|---|
| Varias tarifas de IVA, ICE, propina, descuentos | Hoja Comprobantes con totales por comprobante (Base 0 %, Base gravada total, No objeto, Exento, Descuento, ICE, IVA total, Propina, Total) + hoja **Detalle IVA** con una fila por comprobante y tarifa. |
| Notas de crédito en totales | **Restan**: valores negativos en la hoja Comprobantes y en los totales del Resumen. |
| Resto (aprobado en bloque) | Solo `FALTANTE` se reintenta; `NO_AUTORIZADO` e `INVÁLIDA` son definitivos; hoja "Faltantes" pasa a "No descargados". Cada clave se cuenta en el mes de emisión de la propia clave. Dígito verificador de RUC/cédula que no cuadra: advertencia y continuar con confirmación. El Excel de un mes incluye todos los tipos guardados y el Resumen muestra la fecha de última consulta por tipo. Resultados finales `COMPLETADO` (0), `COMPLETADO_CON_FALTANTES` (1), `FALLIDO` (2), `INTERRUMPIDO` (130); la pregunta de reintento se hace una sola vez. Perfil de Edge sin guardado de contraseñas ni autocompletado. Versión de la ficha técnica en el ADR del RIDE; RIDE de comparación = reales recibidos por correo, anonimizados; guías con una fila por destinatario. |
