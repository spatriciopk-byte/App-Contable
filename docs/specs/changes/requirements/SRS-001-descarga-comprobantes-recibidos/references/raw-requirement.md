# Requerimiento original — SRS-001

> Registro de procedencia. No se edita: las ampliaciones van en archivos nuevos (`raw-requirement-02-….md`).
> Fecha: 2026-11-13. Fuente: conversación con Patricio (dueño del producto).

## Idea inicial (palabras del usuario)

> "Tengo una idea de negocio, quiero descargar facturas del SRI del Ecuador. Entonces necesito automatizar
> esto donde la persona pueda ingresar las credenciales, fecha o periodo. Y luego descargue todas las
> facturas de ese periodo."

> "Lo importante aquí es obtener la información desde el SRI. Me gustaría que fuera un proceso rápido sin
> fallas. [...] Todo esto debe ser local porque yo voy a pasar el ejecutable a mi cliente para que lo
> ejecute."

## Requerimiento en bruto (consolidado al iniciar /requirement-refine)

Motor local (ejecutable para Windows que corre en el PC del cliente) que descarga TODOS los comprobantes
electrónicos RECIBIDOS del SRI de Ecuador de un contribuyente para un período dado. El usuario ingresa sus
credenciales del SRI (RUC/cédula + clave) y el período. Flujo según ADR-001: bot Playwright con Microsoft
Edge inicia sesión en SRI en Línea, va a Comprobantes electrónicos recibidos y descarga el reporte .txt por
mes y tipo (el usuario resuelve el captcha si aparece) para obtener las claves de acceso; luego el web
service SOAP público AutorizacionComprobantesOffline entrega el XML autorizado por clave; se guardan los
XML, se parsean a una base local y se concilia (claves del listado vs XML descargados) con reintentos y
reanudación. Bitácora mensual con capturas solo en errores (ADR-005). Los datos los consumirá después una
app de escritorio con licencias.

## Respuestas de la entrevista (2026-11-13)

| Tema | Respuesta |
|---|---|
| Usuario principal | Contador con varios clientes. **No guarda credenciales**: en cada ejecución ingresa el RUC y la clave del cliente y se ejecuta. |
| Clientes por ejecución | Uno a la vez: el contador elige qué cliente descargar. |
| Período | Rango de meses (desde mes/año hasta mes/año), máximo 12. |
| Tipos de comprobante | Todos (facturas, notas de crédito y débito, retenciones, liquidaciones de compra, guías de remisión), con filtro opcional. |
| Entrega | XML + Excel + PDF (RIDE). Los datos también quedan en la base local para la futura app. |
| Métrica de éxito | 100 % de los comprobantes del listado descargados o reportados como faltantes; un mes típico (~200 comprobantes) en menos de 5 minutos sin intervención salvo el captcha. |
| Repetir un período | Solo se descarga lo nuevo o lo que faltó; el Excel se regenera con todo el período. |
| Interfaz | Consola ahora; ventana de escritorio después. |
| Destino | Por defecto `Documentos\AppContable\<RUC>\<AAAA-MM>\`, con opción de indicar otra carpeta. |
| Sesión del navegador | Se conserva por cliente (perfil persistente por RUC). |
| XML no disponible en el web service (antigüedad, LAB-001) | Decidir tras confirmar en LAB-001 con claves reales. |
| Requisitos, prioridades, umbrales, AC y riesgos propuestos | Aprobados sin cambios. Tiempo máximo de espera del captcha: 5 minutos. |
| Stack de las piezas nuevas | Opciones estándar: openpyxl (Excel), ReportLab + python-barcode (RIDE), PyInstaller (ejecutable). |
