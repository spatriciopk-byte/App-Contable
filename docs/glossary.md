# Glosario

Términos del dominio usados en especificaciones, código y documentación del proyecto.

| Término | Definición |
|---|---|
| **Bitácora** | Registro de ejecución del motor: cada paso con fecha y hora, id de ejecución, estado y, en los errores, una captura de pantalla. Se guarda por mes ([ADR-005](adr/ADR-005-bitacora-trazabilidad-bot.md)). |
| **Clave de acceso** | Número de 49 dígitos que identifica de forma única un comprobante electrónico autorizado: fecha de emisión, tipo, RUC del emisor, ambiente, serie, secuencial, código numérico, tipo de emisión y dígito verificador (módulo 11). |
| **Comprobante electrónico** | Documento tributario emitido en XML y autorizado por el SRI: factura, nota de crédito, nota de débito, comprobante de retención, liquidación de compra o guía de remisión. |
| **Comprobante recibido** | Comprobante electrónico en el que el contribuyente consultado es el receptor (comprador, sujeto retenido, etc.). |
| **Conciliación** | Comparación entre las claves del listado del SRI y los XML efectivamente descargados, con el motivo de cada faltante. |
| **Ejecución** | Una corrida del motor para un cliente y un período; tiene un id de 8 caracteres hexadecimales que une sus eventos y capturas. |
| **Listado (reporte .txt)** | Archivo que el portal SRI en Línea permite descargar en «Comprobantes electrónicos recibidos», con las claves de acceso del mes y tipo consultados. |
| **RIDE** | Representación Impresa del Documento Electrónico: versión PDF legible de un comprobante, con sus datos obligatorios y el código de barras de la clave de acceso. |
| **SRI en Línea** | Portal web del SRI donde el contribuyente inicia sesión con RUC/cédula y clave. |
| **Web service de autorización** | Servicio SOAP público del SRI (`AutorizacionComprobantesOffline`) que, dada una clave de acceso, devuelve el estado y el XML autorizado. |
