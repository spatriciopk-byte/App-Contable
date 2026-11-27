---
id: ADR-001
status: Accepted
last_update: 2026-11-13
deciders: [Patricio (dueño del producto)]
tags: [sri, playwright, msedge, web-service, soap, lopdp, captcha, idempotencia]
supersedes: null
superseded_by: null
emits: [testing/CR-005, security/CR-001, security/CR-002, security/CR-003, security/CR-004]
---

# ADR-001: Estrategia de obtención de comprobantes del SRI

## Contexto

El producto es un motor local que descarga los comprobantes electrónicos **recibidos** por un
contribuyente en un período, desde el SRI de Ecuador. Se distribuirá como ejecutable que corre en el PC
del cliente y luego crecerá a una app de escritorio con licencias (ver
[arquitectura de la solución](../propuestas/arquitectura-solucion.md) y la
[propuesta de descarga de facturas](../propuestas/propuesta-descarga-facturas-sri.md)).

Drivers y restricciones:

- **No existe una API oficial** que liste los comprobantes recibidos: el listado solo está en el portal
  SRI en Línea, detrás de usuario/clave y, a veces, de un reCAPTCHA.
- **Los XML autorizados sí son públicos por clave de acceso**: el web service SOAP
  `AutorizacionComprobantesOffline` responde sin credenciales. El laboratorio
  [LAB-001](../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md) lo probó en vivo: HTTP
  200 en ~0,8 s sin credenciales. Con una clave inventada fechada hace un año respondió `RECHAZADA`
  ("fecha de emisión fuera del rango permitido"); queda pendiente confirmar con claves reales si existe
  un límite de antigüedad.
- **Protección de datos (LOPDP)**: las credenciales del SRI del cliente son datos personales sensibles;
  custodiarlas en servidores propios crea un riesgo legal y operativo.
- **Fiabilidad**: el portal es lento e inestable; un proceso de cientos de comprobantes debe poder
  interrumpirse y reanudarse sin duplicar ni perder documentos.
- **Coste cero** en herramientas y servicios de terceros.

## Decisión

Se adopta una estrategia híbrida y totalmente local:

1. **Listado por portal (solo claves de acceso).** Un bot con Playwright controla el **Microsoft Edge
   instalado en Windows** (`channel="msedge"`), con **ventana visible** y **perfil persistente por RUC** (*actualizado por WI-007: el perfil es nuevo en cada trabajo y se borra al terminar*).
   Inicia sesión en SRI en Línea con las credenciales del cliente y descarga, por mes y tipo de
   comprobante, el reporte `.txt` de "Comprobantes electrónicos recibidos", del que solo se extraen las
   **claves de acceso** (49 dígitos). Si aparece el reCAPTCHA, lo resuelve **el usuario** en la ventana
   visible (human-in-the-loop); **nunca** se usan servicios de resolución de captcha.
2. **XML por web service público.** Los XML autorizados se obtienen del web service SOAP
   `AutorizacionComprobantesOffline`
   (`https://cel.sri.gob.ec/comprobantes-electronicos-ws/AutorizacionComprobantesOffline`, método
   `autorizacionComprobante`), que no requiere credenciales (el cliente SOAP se decide en
   [ADR-004](ADR-004-cliente-soap-propio-httpx-lxml.md)).
3. **Ejecución local.** Todo corre en el PC del cliente; las credenciales del SRI **nunca salen del
   equipo** ni pasan por servidores propios.
4. **Proceso robusto.** Idempotente por clave de acceso, con puntos de control (reanudable), reintentos
   con backoff, concurrencia limitada (4–6 solicitudes simultáneas) y **conciliación final** entre las
   claves del `.txt` y los XML efectivamente descargados.

## Alternativas consideradas

- **Extensión de Chrome**: aprovecharía la sesión del navegador del usuario, pero cada cambio requiere
  revisión de la Chrome Web Store (lento ante cambios del portal) y exige un puente de comunicación con
  la app. Descartada.
- **Robot en servidor con credenciales almacenadas**: centraliza el mantenimiento, pero implica custodiar
  credenciales de terceros (riesgo legal LOPDP), sufre bloqueos de IP de centro de datos y no resuelve el
  captcha sin intervención. Descartada.
- **Ingesta por correo como fuente única**: sencilla, pero no garantiza cobertura total (correos
  perdidos, emisores que no envían). Descartada como fuente única; queda como posible complemento futuro.
- **Scraping de cada XML desde el portal**: lento (una navegación por comprobante) y frágil ante cambios
  del DOM. Descartada.

## Consecuencias

### Positivas

- Las credenciales del cliente permanecen en su equipo: menor exposición legal (LOPDP) y sin
  infraestructura de servidor para el robot.
- El portal se usa solo para obtener el listado; la descarga masiva de XML va por un canal estable,
  rápido y sin sesión.
- El proceso es reanudable y verificable: la conciliación permite reportar faltantes con precisión.
- El captcha no bloquea el producto ni introduce dependencias de servicios dudosos.

### Negativas / trade-offs

- Dependencia del DOM del portal para el listado: los selectores **deben centralizarse** en el adaptador
  del portal (a futuro, recetas remotas JSON firmadas para actualizar sin reinstalar).
- Requiere **Microsoft Edge instalado** en el equipo del cliente.
- Requiere presencia del usuario cuando aparece el captcha.
- El adaptador del portal no se puede probar de forma automatizada sin el portal real: se valida en
  laboratorios y manualmente, y se excluye de la cobertura ([testing/CR-005](../standards/testing.md#criterios-de-cumplimiento)).
- Posible límite de antigüedad del web service aún no confirmado con claves reales.

## Referencias

- [ADR-002: Arquitectura hexagonal (puertos y adaptadores)](ADR-002-arquitectura-hexagonal.md)
- [ADR-004: Cliente SOAP propio del web service de autorización](ADR-004-cliente-soap-propio-httpx-lxml.md)
- [Estándares de pruebas](../standards/testing.md) — criterio emitido `testing/CR-005`
- [Arquitectura de la solución](../propuestas/arquitectura-solucion.md)
- [Propuesta de descarga de facturas del SRI](../propuestas/propuesta-descarga-facturas-sri.md)
- [LAB-001: web service de autorización](../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md)
- [Playwright para Python — canales de navegador](https://playwright.dev/python/docs/browsers)
