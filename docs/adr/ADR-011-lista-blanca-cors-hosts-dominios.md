---
id: ADR-011
status: Accepted
last_update: 2026-11-16
deciders: [Patricio (dueño del producto)]
tags: [seguridad, cors, hosts, dominios, allowlist, toml, configuracion, api]
supersedes: null
superseded_by: null
emits: [security/CR-005, security/CR-006, api/CR-008, api/CR-009]
---

# ADR-011: Lista blanca editable de orígenes CORS, hosts entrantes y dominios salientes

## Contexto

El motor corre en el equipo del contador y maneja credenciales del SRI y datos personales (LOPDP). Hoy no
controla qué páginas web pueden llamar a su API desde un navegador, qué valores de cabecera `Host` acepta,
ni a qué dominios se conecta. [ADR-010](ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md)
vuelve configurable el host de escucha, y con ello un valor distinto de `127.0.0.1` expondría la API a la
red mientras el token actual acepta cualquier valor no vacío; la regla sobre hosts no locales quedó pendiente.

Además, las conexiones salientes deben limitarse a los dominios del SRI para que un cambio de código o de
configuración no envíe datos a otros destinos. Estas políticas de acceso cambian con el tiempo y conviene
poder agregar o quitar entradas sin tocar código.

## Decisión

Se define un único archivo de lista blanca, `config/allowlist.<ambiente>.toml`, versionado y editable, con tres listas:

- `[cors] allowed_origins`: orígenes web que pueden llamar a la API desde un navegador.
- `[inbound] allowed_hosts`: valores permitidos de la cabecera `Host` de las peticiones entrantes.
- `[outbound] allowed_domains`: dominios a los que el motor puede conectarse.

Reglas de diseño:

- Todo lo que no figure en la lista se bloquea. Una lista de orígenes vacía no permite ninguno y el valor `*`
  se rechaza en las tres listas.
- Los **dominios salientes viven solo en este archivo** (fuente única). El módulo `portal_selectors.py` sigue
  concentrando rutas y selectores del portal, pero no define qué dominios están permitidos.
- El archivo se lee con `tomllib` (biblioteca estándar) mediante un puerto en `application/ports` y un
  adaptador en `infrastructure/config`; el dominio y la aplicación no conocen el formato.
- Se carga al arrancar, sin recarga en caliente. Un archivo ausente o inválido termina el arranque con código
  de salida 1 y un mensaje en español.
- Esta lista **cierra la regla de host pendiente de ADR-010**: el motor atiende solo los hosts de
  `allowed_hosts` (por defecto `127.0.0.1` y `localhost`), en lugar de rechazar hosts por una regla fija o
  limitarse a advertir. Las variables `SRI_DESCARGAS_HOST` y `SRI_DESCARGAS_PORT` siguen definiendo dónde
  escucha el servidor; la lista define qué peticiones acepta.

## Alternativas consideradas

- **Variables de entorno en el `.env`:** ya existe el mecanismo, pero una lista que crece es incómoda en una
  variable y el `.env` no se versiona. Descartada: las políticas de acceso deben revisarse en el repositorio.
- **Rechazar hosts no locales por regla fija:** simple, pero impide un despliegue legítimo distinto y no cubre
  CORS ni dominios salientes. Descartada.
- **Solo advertir ante hosts no locales:** no protege. Descartada.
- **Dominios salientes dentro de `portal_selectors.py`:** evita un archivo más, pero mezcla selectores con
  política de seguridad y no cubre el web service. Descartada por decisión del dueño del producto.

## Consecuencias

### Positivas

- Agregar o quitar un origen, host o dominio es editar un archivo y reiniciar el motor.
- Las tres políticas de acceso quedan visibles y revisables en el repositorio.
- Se evita enviar datos a destinos no previstos y se bloquean orígenes web ajenos.

### Negativas / trade-offs

- Un archivo más que mantener y que puede quedar mal configurado; por eso un archivo inválido detiene el
  arranque.
- Los cambios exigen reiniciar el motor.
- Hay que ajustar la regla de `portal_selectors.py` para que los dominios no se dupliquen.
- Un `Host` o un dominio omitido por error bloquea funciones legítimas hasta corregir el archivo.

## Referencias

- [ADR-006: API HTTP local con FastAPI para invocar el bot](ADR-006-api-http-local-fastapi.md)
- [ADR-007: Reutilización de código y diseño abierto a la extensión](ADR-007-reutilizacion-y-extensibilidad.md)
- [ADR-009: Documentación obligatoria de la API junto con cada endpoint](ADR-009-documentacion-de-la-api.md)
- [ADR-010: Estructura por tipo de archivo y configuración por entorno](ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md)
- [Estándares de seguridad](../standards/security.md) · [Estándares de API](../standards/api.md)
- [tomllib](https://docs.python.org/3/library/tomllib.html) · [CORS en Starlette](https://www.starlette.io/middleware/#corsmiddleware)
