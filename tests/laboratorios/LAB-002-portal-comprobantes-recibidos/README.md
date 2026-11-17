# LAB-002: Portal SRI en Línea — comprobantes electrónicos recibidos

- **Estado:** Viable → pasa a código
- **Fecha:** 2026-11-13
- **Autor:** —
- **Pasa a:** [SRS-001](../../../docs/specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md) (cierra su último pendiente)

## Pregunta

En «Comprobantes electrónicos recibidos» del portal SRI en Línea: ¿qué filtros ofrece la consulta (año,
mes, día, tipo) y si filtran por fecha de emisión? ¿Qué formato tiene el listado `.txt` que se descarga
(columnas, separador, codificación) y en qué columna está la clave de acceso? ¿Cuándo aparece el captcha?

## Hipótesis

La consulta filtra por año, mes, día («Todos») y tipo de comprobante; el captcha aparece al consultar; el
`.txt` es texto separado por tabulaciones con una fila por comprobante y una columna con la clave de
acceso de 49 dígitos.

## Cómo ejecutarlo

```powershell
# Pide todo en pantalla
.venv\Scripts\python.exe tests\laboratorios\LAB-002-portal-comprobantes-recibidos\explorar_portal.py

# Período en la línea de comandos: año mes día [tipos] (día 0 = todo el mes; tipos 1,2,3,4,6)
.venv\Scripts\python.exe tests\laboratorios\LAB-002-portal-comprobantes-recibidos\explorar_portal.py 2026 11 0 1,3
```

1. El script pide el **período** y los **tipos**. Se puede pedir el **mes en curso**, pero **no el día
   de hoy** ni fechas futuras (con día 0 del mes en curso, el día 1 del mes se rechaza porque solo
   tendría el día de hoy).
2. Pide el **usuario** (cédula de 10 dígitos o RUC de 13) y la **contraseña** (oculta al escribir).
   Solo viven en memoria: no se guardan, no se registran y el HTML guardado vacía los campos de clave.
3. Abre Edge con un perfil propio del laboratorio (gestor de contraseñas desactivado), inicia sesión,
   consulta cada tipo y descarga el **listado (.txt)**. Si el SRI muestra un captcha visible, se
   resuelve a mano en la ventana.
4. Junta las claves de todos los listados en **`salida\claves_<período>.txt`**, con el mismo formato que
   `claves_prueba.txt` del LAB-001 (una clave por línea y una nota tras `#`: tipo · fecha de emisión ·
   serie · emisor). Es la entrada del LAB-001 y del [LAB-003](../LAB-003-prueba-integral/README.md).

Todo queda en `salida\` (ignorada por git): capturas y HTML de cada página, los listados descargados,
el archivo de claves y `resumen.json`. **Contiene datos reales del contribuyente.**

Formato observado del listado `.txt`: separado por tabulaciones, codificación Latin-1, encabezado en la
primera línea con 12 columnas (`RUC_EMISOR`, `RAZON_SOCIAL_EMISOR`, `TIPO_COMPROBANTE`,
`SERIE_COMPROBANTE`, `CLAVE_ACCESO`, `FECHA_AUTORIZACION`, `FECHA_EMISION`, `IDENTIFICACION_RECEPTOR`,
`VALOR_SIN_IMPUESTOS`, `IVA`, `IMPORTE_TOTAL`, `NUMERO_DOCUMENTO_MODIFICADO`).

## Resultado

**Corridas del 2026-11-14** (facturas; octubre y noviembre de 2026; capturas y HTML en `salida\`, ignorada por git):

- **Filtros de la consulta** («Comprobantes electrónicos recibidos»): año, mes, día (`Todos` = mes completo) y tipo
  de comprobante. El filtro es **por fecha de emisión**: las 87 claves del listado de octubre de 2026 tienen
  emisión en octubre.
- **Tipos que ofrece el portal** (valor del selector → tipo): `1` factura, `2` liquidación de compra, `3` nota de
  crédito, `4` nota de débito y `6` retención. **La guía de remisión no está.** Son códigos propios del portal, distintos
  de los del SRI (`01`, `03`, `04`, `05`, `07`).
- **Listado `.txt`:** se descarga con «Descargar reporte»; separado por tabulaciones, codificación Latin-1, con
  encabezado en la primera línea y 12 columnas (`RUC_EMISOR`, `RAZON_SOCIAL_EMISOR`, `TIPO_COMPROBANTE`,
  `SERIE_COMPROBANTE`, `CLAVE_ACCESO`, `FECHA_AUTORIZACION`, `FECHA_EMISION`, `IDENTIFICACION_RECEPTOR`,
  `VALOR_SIN_IMPUESTOS`, `IVA`, `IMPORTE_TOTAL`, `NUMERO_DOCUMENTO_MODIFICADO`). La clave de acceso está en
  `CLAVE_ACCESO`. Octubre: 88 líneas (87 claves).
- **Captcha:** es un reCAPTCHA invisible que se dispara al pulsar «Consultar». En las corridas no apareció un
  desafío visible; si el SRI lo exige, se resuelve a mano en la ventana.
- **Sesión:** con el perfil persistente de Edge la sesión se reutilizó sin volver a mostrar el formulario de inicio de
  sesión (`#usuario`, `#password`, `#kc-login`).

## Conclusión

**Viable.** El portal permite obtener, con sesión y sin intervención salvo un captcha visible eventual, el listado
de claves por mes y tipo en un formato estable. Es la entrada del web service (LAB-001) y se confirmó de punta a punta
en el [LAB-003](../LAB-003-prueba-integral/README.md).

Para implementar (US-005 y US-006):

- El registro de tipos debe mapear el **código del portal** (`1`, `2`, `3`, `4`, `6`) al código del SRI (`01`, `03`,
  `04`, `05`, `07`); la guía de remisión (`06`) no se obtiene por esta vía.
- El período se filtra por **fecha de emisión**, por lo que el mes del listado coincide con el mes de emisión.
- Las URLs y los selectores observados (`frmPrincipal:ano`, `:mes`, `:dia`, `:cmbTipoComprobante`, `:btnBuscar`,
  `:lnkTxtlistado`) deben vivir en un único módulo (`security/CR-004`).
