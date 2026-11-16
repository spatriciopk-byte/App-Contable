# LAB-001: Web service de autorización del SRI

- **Estado:** En curso
- **Fecha:** 2026-11-13
- **Autor:** —
- **Pasa a:** —

## Pregunta

¿Con **solo la clave de acceso** (sin usuario, contraseña ni captcha), el web service público `AutorizacionComprobantesOffline` del SRI devuelve el XML autorizado completo del comprobante? ¿Cuánto tarda?

## Hipótesis

Sí. Es el servicio que usan los sistemas de facturación para consultar el estado de autorización; con la clave de acceso responde `estado = AUTORIZADO` y el comprobante dentro de `<comprobante>` (CDATA). Se espera una respuesta en menos de 2 segundos.

## Cómo ejecutarlo

Las claves reales de prueba viven en `claves_prueba.txt` de esta carpeta (**ignorado por git**: no se
versiona porque son datos reales). Para agregar más, abre ese archivo y pon una clave de 49 dígitos por
línea, con una nota opcional después de `#`. En un equipo nuevo, copia
[`claves_prueba.ejemplo.txt`](claves_prueba.ejemplo.txt) como `claves_prueba.txt`.

```powershell
# Probar todas las claves del archivo (muestra un resumen al final)
.venv\Scripts\python.exe tests\laboratorios\LAB-001-web-service-autorizacion\descargar_xml.py

# Probar una sola clave
.venv\Scripts\python.exe tests\laboratorios\LAB-001-web-service-autorizacion\descargar_xml.py <clave>

# Probar otro archivo de claves con el mismo formato (p. ej. el que genera el LAB-002)
.venv\Scripts\python.exe tests\laboratorios\LAB-001-web-service-autorizacion\descargar_xml.py tests\laboratorios\LAB-002-portal-comprobantes-recibidos\salida\claves_2026-11-todos.txt
```

Cada clave hace **una** consulta al web service. Las respuestas y los XML quedan en `salida\`
(ignorada por git). Para responder la pregunta de antigüedad conviene tener claves de este mes, de hace
unos 6 meses y de hace más de un año.

## Resultado

**Prueba preliminar (2026-11-13) con una clave inventada pero con formato válido:**

- El web service respondió **HTTP 200 en 0,81 s**, sin pedir usuario, contraseña ni captcha.
- Respuesta: `estado = RECHAZADA`, mensaje 80 *"ERROR EN LA ESTRUCTURA DE LA CLAVE DE ACCESO — la fecha
  de emisión está fuera del rango permitido"* (clave con fecha de hace un año que no existe).

**Ejecución 1 con claves reales (2026-11-13), 3 facturas de `claves_prueba.txt`:**

| Emisión | Primer intento | Reintento | Tiempo | Versión XML |
|---|---|---|---|---|
| 10/11/2026 | HTTP 302 (redirección a `181.113.227.222`) | AUTORIZADO | 0,37 s | — |
| 07/11/2026 | AUTORIZADO | — | 0,31 s | 1.1.0 |
| 28/10/2026 | AUTORIZADO | — | 0,28 s | 2.1.0 |

Hallazgos:

1. ✅ Con solo la clave se obtiene el XML autorizado completo en ~0,3 s por consulta: con 5 consultas
   simultáneas, ~200 comprobantes toman del orden de 15–20 s (NFR-001 del SRS-001 holgado).
2. ⚠️ El SRI responde **intermitentemente con HTTP 302** hacia una IP en lugar del XML; al repetir,
   responde bien. Es una falla transitoria: las redirecciones deben **reintentarse** y **nunca seguirse**
   (la IP no es un dominio del SRI).
3. ✅ Una factura puede tener **varias tarifas de IVA** (0 % y 15 % en la misma) y descuento: confirma la
   hoja «Detalle IVA» del Excel del SRS-001.
4. ⚠️ Conviven **versiones distintas del XML** (1.1.0 y 2.1.0): el lector debe soportarlas todas y las
   pruebas deben tener fixtures (anonimizados) de cada versión.
5. ❓ Sin respuesta todavía: ¿el web service entrega comprobantes **antiguos**? La clave real más antigua
   tiene 16 días. Faltan claves de hace ~6 meses y de más de un año.

## Conclusión

_Pendiente._
