# Vuelta 4 — Comprobantes que el web service no entrega

> Registro de procedencia. Fecha: 2026-11-13. Fuente: Patricio (dueño del producto).

Contexto: en LAB-001 el web service respondió `RECHAZADA` con el mensaje 80 «fecha de emisión fuera del
rango permitido» para una clave de hace un año (inventada). Con 3 claves reales recientes, todas se
obtuvieron (una tras reintentar un HTTP 302 transitorio). Aún no hay claves reales antiguas.

Decisión del usuario (palabras textuales): «comprobantes antiguos ponles el error que devuelva el sri como
no se lograron descargar o algo así».

Interpretación aplicada al SRS-001:

- No se implementa una vía de respaldo por el portal.
- Una clave rechazada por su fecha queda `FALTANTE` con motivo `FUERA_DE_RANGO`.
- Para toda clave no descargada se conserva y muestra el mensaje que devolvió el SRI (nuevo FR-020).
