# App-Contable — Motor de descargas SRI

Motor local en Python que descarga automáticamente los **comprobantes electrónicos recibidos** (facturas, notas de crédito, retenciones, etc.) de un contribuyente desde el **SRI de Ecuador** para un período dado. Un bot (Playwright con Microsoft Edge) inicia sesión en SRI en Línea con las credenciales del cliente y obtiene el listado de claves de acceso; luego el web service SOAP público de autorización del SRI entrega el XML autorizado de cada comprobante, que se guarda y procesa localmente.

Todo se ejecuta en el equipo del cliente (las credenciales nunca salen de su PC) y se distribuirá como ejecutable. Es la base de datos de una futura aplicación de escritorio contable con licenciamiento; las propuestas de negocio y de arquitectura están en [`docs/propuestas/`](docs/propuestas/).
