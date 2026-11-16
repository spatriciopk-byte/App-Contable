---
id: ADR-008
status: Accepted
last_update: 2026-11-16
deciders: [Patricio (dueño del producto)]
tags: [almacenamiento, carpetas, estructura-de-salida, configuracion, logs]
supersedes: null
superseded_by: null
emits: []
---

# ADR-008: Estructura de carpetas de salida por cliente y mes

## Contexto

El motor guarda por cada cliente los listados del SRI, los XML, los PDF (RIDE) y un Excel por mes. La
estructura ya se había definido en el SRS-001 (sección 9.1) y en la propuesta de arquitectura, pero no
estaba registrada como decisión. Con la API ([ADR-006](ADR-006-api-http-local-fastapi.md)) la aplicación
consumidora no debe elegir rutas en cada petición, así que hace falta fijar una sola estructura y dónde se
configuran las carpetas raíz. Los logs del bot ya tienen su ubicación en
[ADR-005](ADR-005-bitacora-trazabilidad-bot.md).

## Decisión

Los archivos de salida se organizan siempre por **cliente → año-mes de emisión → tipo de archivo**, bajo
una carpeta raíz de destino:

```
<destino>\<identificación>\<AAAA-MM>\
├── listados\                                          (reportes .txt originales del SRI)
├── xml\<clave>.xml
├── pdf\<clave>.pdf
└── comprobantes_<identificación>_<AAAA-MM>.xlsx
```

- `<identificación>` es la cédula o el RUC del cliente; `<AAAA-MM>` es el **mes de emisión** del
  comprobante que indica su clave de acceso, sin importar en qué listado apareció.
- La carpeta raíz `<destino>` y la carpeta raíz de logs **no se piden en la API**: se configuran al arrancar
  el servidor (variable de entorno o argumento). Por defecto, `<destino>` es `Documentos\AppContable` y los
  logs siguen el ADR-005 (`%LOCALAPPDATA%\AppContable\logs\AAAA-MM\`). Si alguna carpeta no se puede crear o
  escribir, el servidor no arranca y lo informa en español.
- La base de datos local es única para todos los clientes
  (`%LOCALAPPDATA%\AppContable\datos\app_contable.db`) y no forma parte de esta estructura.

## Alternativas consideradas

- **Pedir la carpeta de destino en cada petición:** más flexible, pero cada llamada podría producir una
  estructura distinta y la aplicación consumidora tendría que gestionar rutas.
- **Organizar por mes y luego por cliente:** descartada; el contador trabaja por cliente y esa agrupación
  facilita entregarle o respaldar todo lo de un cliente.

## Consecuencias

### Positivas
- Una sola estructura predecible para cualquier consumidor de la API y para la futura app de escritorio.
- Los archivos de un cliente quedan juntos y por mes, con nombres que no se repiten.

### Negativas
- Cambiar la raíz requiere reiniciar el servidor.
- Las rutas incluyen la identificación completa del cliente (no se oculta, a diferencia de los logs).

## Referencias

- [ADR-005: Bitácora mensual con capturas](ADR-005-bitacora-trazabilidad-bot.md) — ubicación de los logs.
- [ADR-006: API HTTP local con FastAPI](ADR-006-api-http-local-fastapi.md)
- [SRS-001, sección 9.1](../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md)
- [Arquitectura de la solución](../propuestas/arquitectura-solucion.md)
