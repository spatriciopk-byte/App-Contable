---
id: ADR-005
status: Accepted
last_update: 2026-11-13
deciders: [Patricio (dueño del producto)]
tags: [observabilidad, logs, bitacora, trazabilidad, capturas, playwright, lopdp]
supersedes: null
superseded_by: null
emits: [observability/CR-001, observability/CR-002, observability/CR-003, observability/CR-004, observability/CR-005, observability/CR-006, observability/CR-007]
---

# ADR-005: Bitácora mensual con capturas para la trazabilidad del bot

## Contexto

El motor ([ADR-001](ADR-001-estrategia-obtencion-comprobantes-sri.md)) automatiza el portal SRI en Línea
con un bot que corre **sin supervisión técnica en el PC del cliente**. Cuando algo falla (cambio del
portal, captcha, sesión caída, red lenta, el SRI fuera de servicio), hace falta saber **qué hizo el bot,
en qué paso se quedó y qué vio en pantalla**, sin acceso remoto al equipo. El cliente debe poder enviar
esa evidencia a soporte, y la futura app de escritorio debe poder leerla para mostrar el historial de
ejecuciones.

Restricciones: el ejecutable puede instalarse en una carpeta sin permisos de escritura (p. ej.
`Program Files`); el log no puede crecer sin control; y por la LOPDP la evidencia no debe exponer la
contraseña del SRI ni datos identificables más allá de lo necesario.

## Decisión

Se mantiene una **bitácora de ejecución** propia del motor:

- **Ubicación:** `%LOCALAPPDATA%\AppContable\logs\`, la carpeta estándar de Windows para datos de apps.
- **Partición mensual:** una carpeta por mes `AAAA-MM\` con la bitácora de ese mes, para que ningún
  archivo crezca demasiado.
- **Doble formato:** cada evento se escribe en `bitacora_AAAA-MM.log` (texto legible por una persona) y
  en `bitacora_AAAA-MM.jsonl` (JSON Lines, una línea por evento, para que la app de escritorio lo procese).
- **Identificador de ejecución:** cada corrida del bot genera un id corto (8 caracteres hexadecimales)
  que une todos sus eventos y capturas.
- **Eventos:** fecha y hora con milisegundos y zona horaria, id de ejecución, número y nombre del paso,
  estado y detalle. Cada ejecución registra un evento de **inicio** y uno de **fin** (`EXITOSO`,
  `FALLIDO` o `INTERRUMPIDO`) con el último paso alcanzado: así se sabe dónde se quedó.
- **Capturas de pantalla:** **solo cuando ocurre un error** (el evento con estado `ERROR`), para
  ver qué mostraba el portal en el momento del fallo. Los pasos exitosos quedan registrados solo en la
  bitácora, sin captura. Las capturas se guardan en `capturas\` del mes con el nombre `AAAAMMDD-HHMMSS-mmm_<ejecucion>_pNN_<paso>.png` y
  referenciadas desde el evento.
- **Retención:** al iniciar, se eliminan las carpetas de meses con más de 12 meses de antigüedad
  (bitácora y capturas), lo que cubre un ciclo tributario completo.
- **Privacidad:** la contraseña nunca se registra y el RUC se muestra parcialmente oculto
  (`17xxxxxxxx001`).
- **Salida única:** el código de producción no escribe en consola con `print()`; los mensajes pasan por
  la bitácora (la interfaz de línea de comandos es la única que muestra texto al usuario).

## Alternativas consideradas

- **Solo texto plano:** fácil de leer, pero la app de escritorio tendría que interpretar texto libre.
- **Solo JSON Lines:** fácil de procesar, pero incómodo para que una persona lo lea al dar soporte.
- **Un único archivo con rotación por tamaño:** no permite ubicar los eventos por período tributario y
  deja las capturas sin una partición natural.
- **Captura en cada paso del portal (y en errores):** muestra el camino visual completo del bot, pero
  multiplica el espacio en disco y la cantidad de imágenes con datos del cliente. Se descartó: la
  bitácora de texto ya registra cada paso con fecha y hora, y la imagen solo aporta valor en el fallo.
- **Logs junto al ejecutable:** fácil de encontrar, pero falla si el programa se instala en una carpeta
  sin permisos de escritura.
- **Conservar todo el historial / 6 meses:** el historial completo crece sin límite por las capturas; 6
  meses no cubre un año tributario.

## Consecuencias

### Positivas

- Trazabilidad completa de cada ejecución: qué hizo el bot, dónde se quedó y qué mostraba el portal
  cuando falló.
- Pocas capturas: menos espacio en disco y menos imágenes con datos del cliente.
- Soporte remoto posible: el cliente envía la carpeta del mes.
- La app de escritorio puede leer el `.jsonl` para mostrar el historial y el estado de las ejecuciones.
- El tamaño en disco queda acotado por la partición mensual y la retención de 12 meses.

### Negativas / trade-offs

- Cada evento se escribe dos veces (texto y JSON).
- Las capturas pueden mostrar datos de comprobantes del cliente: la carpeta de logs es información
  sensible y se trata como tal.
- Cuando el error aparece pasos después de la causa real, solo se tiene la imagen del momento del fallo;
  los pasos anteriores se reconstruyen con la bitácora de texto.
- Un captcha no es un error: no genera captura. Si el usuario no lo resuelve a tiempo, el tiempo de
  espera agotado sí es un error y genera captura.

## Referencias

- [Estándares de observabilidad](../standards/observability.md) — criterios emitidos `observability/CR-001` a `CR-007`
- [ADR-001: Estrategia de obtención de comprobantes del SRI](ADR-001-estrategia-obtencion-comprobantes-sri.md)
- [Estándares de seguridad](../standards/security.md) — protección de credenciales
- [JSON Lines](https://jsonlines.org/) · [Python logging](https://docs.python.org/3/library/logging.html)
