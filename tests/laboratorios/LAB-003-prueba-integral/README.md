# LAB-003: Prueba integral portal → claves → web service → XML

- **Estado:** Viable → pasa a código
- **Fecha:** 2026-11-13
- **Autor:** —
- **Pasa a:** [SRS-001](../../../docs/specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md)

## Pregunta

¿El flujo completo funciona de punta a punta para un período real: el portal entrega el listado de
claves (LAB-002) y el web service devuelve el XML autorizado de **todas** esas claves (LAB-001)? ¿Los
importes del listado coinciden con los del XML? ¿Cuánto tarda cada etapa?

## Hipótesis

Todas las claves del listado se obtienen como `AUTORIZADO` (algunas tras reintentar por el HTTP 302
intermitente), el `IMPORTE_TOTAL` del listado coincide con `importeTotal` del XML, y la etapa del web
service tarda ~0,3 s por clave.

## Cómo ejecutarlo

Reutiliza las funciones de los dos laboratorios anteriores (no copia código).

```powershell
# Flujo completo: pide período, tipos, usuario y contraseña (la contraseña no se guarda)
.venv\Scripts\python.exe tests\laboratorios\LAB-003-prueba-integral\prueba_integral.py

# Con el período en la línea de comandos (año mes día [tipos]); usuario y contraseña se piden igual
.venv\Scripts\python.exe tests\laboratorios\LAB-003-prueba-integral\prueba_integral.py 2026 11 0

# Solo la etapa del web service, con un archivo de claves ya generado por el LAB-002
.venv\Scripts\python.exe tests\laboratorios\LAB-003-prueba-integral\prueba_integral.py --claves tests\laboratorios\LAB-002-portal-comprobantes-recibidos\salida\claves_2026-11-todos.txt
```

1. **Portal (LAB-002):** sesión, listado `.txt` por tipo y `claves_<período>.txt` en la salida del LAB-002.
2. **Web service SOAP (LAB-001):** XML de cada clave en `salida\xml\`, con hasta **5 intentos** y espera
   creciente (**2, 4, 8 y 16 s**) ante errores HTTP o de red; las redirecciones nunca se siguen.
3. **Pasada final:** las claves que agotaron los 5 intentos (`FALLA_TRANSITORIA`) se reintentan al
   final, tras esperar 30 s, con la misma política de reintentos.
4. **Cruce:** compara `IMPORTE_TOTAL` del listado con `importeTotal` del XML (las retenciones no lo tienen).
5. **Resumen:** en pantalla y en `salida\resumen.json` (ignorada por git): claves, autorizados, estados,
   reintentos, recuperadas en la pasada final, importes distintos y tiempos. Incluye un **aviso de los
   comprobantes que el web service SOAP del SRI no entregó**, con tipo, fecha, serie, emisor, clave,
   estado (`FALLA_TRANSITORIA`, `NO_ENCONTRADO`, `NO AUTORIZADO`…), código HTTP y mensaje del SRI. Esas
   claves quedan en `salida\claves_faltantes.txt` para reintentarlas con `--claves`. Termina con código
   0 solo si todo se descargó y cuadra.

## Resultado

**Ejecución 1 (2026-11-13), etapa del web service con `--claves`** sobre el archivo que generó el LAB-002
para noviembre de 2026 (mes en curso, facturas):

- 6 claves en el listado → **6 XML `AUTORIZADO`**, sin reintentos.
- **Importes: 6 de 6 coinciden** entre `IMPORTE_TOTAL` del listado e `importeTotal` del XML.
- Tiempo del web service: 2,7 s en total (~0,46 s por clave, secuencial).
- Error corregido durante la corrida: el LAB-001 creaba su carpeta de salida sin `parents=True` y
  fallaba al usar una subcarpeta (`salida\xml`).

**Ejecución 2 (2026-11-13), octubre de 2026, 22 facturas** (3 intentos con 1 y 2 s de espera):

- 20 `AUTORIZADO`, **2 `FALLA_TRANSITORIA`** (HTTP 302 en los 3 intentos); 6 claves necesitaron
  reintento. Cerca de **1 de cada 3 consultas** recibió un 302. Importes: 20 de 20 coinciden.
- Ajuste: 5 intentos con 2, 4, 8 y 16 s de espera, pasada final y aviso de faltantes del SOAP.

**Ejecución 3 (2026-11-13), mismas 22 claves con el ajuste:**

- **22 de 22 `AUTORIZADO`**; 5 necesitaron reintento (una, 2 reintentos) y ninguna llegó a la pasada
  final. Importes: 22 de 22 coinciden. Tiempo del web service: 22,7 s.
- La pasada final y el aviso de faltantes se verificaron simulando fallas del SRI (sin red).

**Ejecución 4 (2026-11-14), corrida completa con la etapa del portal, octubre de 2026, facturas:**

- Portal: 87 claves en 17,0 s. Web service: **87 de 87 `AUTORIZADO`**, sin reintentos, **0 importes distintos** y
  27,7 s en total (~0,32 s por clave).

## Conclusión

**Viable.** El flujo portal → claves → web service → XML funciona de punta a punta con datos reales y los importes del
listado coinciden con los del XML. El 302 intermitente del SRI se absorbe con 5 intentos y esperas crecientes; una
redirección nunca se sigue. Insumo de [US-005](../../../docs/specs/changes/user-stories/US-005-sesion-reutilizable-portal/README.md),
[US-006](../../../docs/specs/changes/user-stories/US-006-listado-claves-por-tipo/README.md) y
[US-007](../../../docs/specs/changes/user-stories/US-007-descarga-xml-por-clave/README.md).
