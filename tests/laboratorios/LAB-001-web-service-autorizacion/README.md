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

1. Toma cualquier factura electrónica que tengas en PDF (RIDE) y copia su **clave de acceso de 49 dígitos**.
2. Ejecuta:

```powershell
.venv\Scripts\python.exe tests\laboratorios\LAB-001-web-service-autorizacion\descargar_xml.py 1311202501179001691900120010020001234561234567813
```

3. Revisa la consola y el XML guardado en `tests\laboratorios\LAB-001-web-service-autorizacion\salida\` (ignorada por git).

## Resultado

**Prueba preliminar (2026-11-13) con una clave inventada pero con formato válido:**

- El web service respondió **HTTP 200 en 0,81 s**, sin pedir usuario, contraseña ni captcha. ✅ Confirma que el servicio es público y rápido.
- Respuesta: `estado = RECHAZADA`, mensaje 80 *"ERROR EN LA ESTRUCTURA DE LA CLAVE DE ACCESO — la fecha de emisión está fuera del rango permitido"*.
- ⚠️ **Hallazgo a investigar:** la clave usaba fecha 13/11/2025 (hace un año). Hay que confirmar con claves reales de distintas antigüedades si el servicio **limita la antigüedad** de los comprobantes que se pueden consultar, o si ese mensaje solo aparece porque la clave no existe. Esto define si las descargas históricas (años anteriores) necesitan otra vía.

_Pendiente: ejecutar con claves reales (una de este mes, una de hace 6 meses y una de hace más de un año)._

## Conclusión

_Pendiente._
