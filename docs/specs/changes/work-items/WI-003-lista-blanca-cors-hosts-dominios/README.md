---
id: WI-003
type: work-item
status: Ready
kind: security-update
repository: App-Contable
assignee: "Patricio"
---
# WI-003: Lista blanca editable de orígenes CORS, hosts entrantes y dominios salientes

## Descripción

Hoy el motor no controla qué orígenes web pueden llamar a su API, qué valores de cabecera `Host` acepta ni a qué dominios se conecta. Se quiere un archivo de lista blanca, versionado y editable (`config/allowlist.<ambiente>.toml`), con tres listas independientes a las que se pueda agregar o quitar entradas sin tocar código: orígenes CORS permitidos, hosts permitidos en las peticiones entrantes y dominios permitidos en las conexiones salientes. Todo lo que no figure en la lista se bloquea.

## Contexto

Con [WI-002](../WI-002-configuracion-por-environment/README.md) el host de escucha pasa a ser configurable, y quedó pendiente decidir si el motor debe rechazar hosts no locales. La lista de hosts entrantes resuelve esa decisión: el motor solo atiende peticiones cuyo `Host` esté en la lista. La lista de dominios salientes limita las conexiones a los dominios del SRI (portal SRI en Línea y web service de autorización), en línea con la privacidad de LOPDP y con [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md). Esta lista y las variables de entorno de WI-002 son complementarias: el `.env` guarda valores de despliegue (host y puerto de escucha) y `allowlist.toml` guarda políticas de acceso que se versionan.

## Fuera de alcance

- La carga de host y puerto desde el `.env`: es [WI-002](../WI-002-configuracion-por-environment/README.md).
- Recarga en caliente de la lista: los cambios se aplican al reiniciar el motor.
- Autenticación y validación real del token (hoy `AnyTokenValidator`): se aborda aparte.
- Listas por cliente o por contribuyente: la lista es una sola para todo el motor.

## Reglas de negocio

- **BR-01:** La lista de orígenes CORS vacía NO DEBE permitir ningún origen, y el valor `*` NO DEBE aceptarse en ninguna de las tres listas. → verificado por AC-001, AC-006
- **BR-02:** Una conexión saliente a un dominio que no figure en la lista NO DEBE realizarse; el bloqueo DEBE registrarse en la bitácora sin credenciales ni datos del contribuyente. → verificado por AC-003
- **BR-03:** La coincidencia de dominios DEBE ser exacta o por subdominio explícito; un dominio que solo termina igual (`evilsri.gob.ec`) NO DEBE coincidir con `sri.gob.ec`. → verificado por AC-003

## Dependencias

- [WI-002](../WI-002-configuracion-por-environment/README.md) — carga de configuración por entorno y el host configurable; debe estar integrado antes.
- `tomllib` (biblioteca estándar de Python 3.12) — lectura del archivo; no añade dependencias.
- `CORSMiddleware` y `TrustedHostMiddleware` de Starlette (incluidos con FastAPI) — aplican las listas CORS y de hosts entrantes.
- `infrastructure/sri_portal`, `infrastructure/sri_web_service` — adaptadores que validan cada URL antes de conectarse.
- `application/ports/` — puerto de lectura de la lista blanca; `infrastructure/config/` — adaptador que lee el TOML.

## Referencias

- **Arquitectura:** [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md), [ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md), [ADR-009](../../../../adr/ADR-009-documentacion-de-la-api.md), [ADR-010](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md); [ADR-011](../../../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md).
- **Estándares:** [security](../../../../standards/security.md), [api](../../../../standards/api.md).
- **Documentación técnica:** [contrato de la API](../../../../architecture/api-descargas/README.md), [manual de la API](../../../../manual-api/README.md).

## Criterios de aceptación

- **AC-001 (Seguridad):** La API DEBE responder con cabeceras CORS solo a las peticiones cuyo origen figure en `[cors] allowed_origins`; con la lista vacía NO DEBE permitir ningún origen.
  Casos de prueba: [TC-001](./test-cases/TC-001-ac001-varios-origenes-solo-listados-limite.md) · [TC-002](./test-cases/TC-002-ac001-origen-con-esquema-o-puerto-distinto-limite.md)
- **AC-002 (Seguridad):** La API DEBE rechazar con HTTP 400 toda petición cuya cabecera `Host` no figure en `[inbound] allowed_hosts`, respondiendo con el formato único de error y el código `HOST_NOT_ALLOWED` (mensaje en español, sin repetir el valor recibido).
  Casos de prueba: [TC-003](./test-cases/TC-003-ac002-host-rechazado-formato-unico-error.md) · [TC-004](./test-cases/TC-004-ac002-host-con-puerto-permitido-limite.md)
- **AC-003 (Seguridad):** El motor DEBE ofrecer un guardián de URLs salientes (`OutboundUrlGuard`) y un cliente `httpx` que lo aplique a cada petición antes de conectarse; una URL cuyo dominio no figure en `[outbound] allowed_domains` DEBE bloquearse, registrarse con el logger estándar (sin credenciales ni datos del contribuyente) y no producir ninguna conexión. Los adaptadores `sri_portal` y `sri_web_service`, cuando se implementen, DEBEN usar ese cliente.
  Casos de prueba: [TC-005](./test-cases/TC-005-ac003-guardian-dominio-listado-permitido-happy.md) · [TC-006](./test-cases/TC-006-ac003-guardian-dominio-no-listado-bloquea-error.md) · [TC-007](./test-cases/TC-007-ac003-guardian-sufijo-falso-y-subdominio-limite.md) · [TC-008](./test-cases/TC-008-ac003-cliente-redireccion-a-dominio-no-permitido-error.md) · [TC-009](./test-cases/TC-009-ac003-bloqueo-registrado-sin-datos-sensibles-error.md)
- **AC-004 (Mantenibilidad):** Agregar o quitar una entrada de cualquiera de las tres listas DEBE requerir solo editar el archivo de lista blanca del ambiente (`config/allowlist.<ambiente>.toml`) y reiniciar el motor, sin cambios de código.
  Casos de prueba: [TC-010](./test-cases/TC-010-ac004-editar-lista-y-reiniciar-aplica-el-cambio-happy.md)
- **AC-005 (Mantenibilidad):** El archivo se DEBE leer mediante un puerto en `application/ports` y un adaptador en `infrastructure/config`, sin que `domain` ni `application` importen la lectura del TOML.
  Casos de prueba: [TC-011](./test-cases/TC-011-ac005-dominio-y-aplicacion-no-importan-tomllib-happy.md)
- **AC-006 (Fiabilidad):** Un archivo ausente, con TOML inválido, con tipos incorrectos, con entradas vacías o con el valor `*` DEBE terminar el arranque con código de salida 1 y un mensaje en español que nombre la sección y la clave, sin iniciar el servidor.
  Casos de prueba: [TC-012](./test-cases/TC-012-ac006-toml-con-sintaxis-invalida-error.md) · [TC-013](./test-cases/TC-013-ac006-entradas-vacias-o-solo-espacios-limite.md) · [TC-014](./test-cases/TC-014-ac006-valor-comodin-en-las-tres-listas-error.md) · [TC-015](./test-cases/TC-015-ac006-seccion-o-clave-ausente-error.md)
- **AC-007 (Seguridad):** Los archivos `config/allowlist.dev.toml`, `config/allowlist.qa.toml` y `config/allowlist.prod.toml` DEBEN estar versionados con valores por defecto seguros: en dev, orígenes CORS solo `http://127.0.0.1:3000`; en qa y prod, orígenes vacíos; en los tres, hosts `127.0.0.1` y `localhost` y dominios salientes `cel.sri.gob.ec` y `srienlinea.sri.gob.ec`. La lista de orígenes DEBE llevar un comentario que indique que, si se cambia de dominio o se quiere que otro sitio se conecte, su origen DEBE agregarse ahí; y cada lista DEBE llevar comentarios que expliquen cómo editarla.
  Casos de prueba: [TC-016](./test-cases/TC-016-ac007-allowlist-versionada-con-valores-por-defecto-happy.md) · [TC-017](./test-cases/TC-017-ac007-comentarios-explican-como-editar-happy.md) · [TC-030](./test-cases/TC-030-ac007-origenes-cors-por-ambiente-limite.md)
- **AC-008 (Mantenibilidad):** El manual de la API, el contrato técnico y el OpenAPI DEBEN documentar las tres listas, el comportamiento de CORS y el error por host no permitido.
  Casos de prueba: [TC-018](./test-cases/TC-018-ac008-documentacion-de-listas-y-host-not-allowed-happy.md)
- **AC-009 (Mantenibilidad):** ADR-011 DEBE registrar la decisión, y los estándares `security` y `api` DEBEN incorporar los criterios verificables correspondientes, con su validación en `scripts/arch/checks/`.
  Casos de prueba: [TC-019](./test-cases/TC-019-ac009-criterios-de-seguridad-y-api-verificados-happy.md)
- **AC-010 (Fiabilidad):** Las pruebas, Ruff, mypy, import-linter y `scripts/arch/verify.py` DEBEN pasar, con cobertura mínima del 80 %.
  Casos de prueba: [TC-020](./test-cases/TC-020-ac010-bateria-de-calidad-completa-happy.md)
- **AC-011 (Seguridad):** La validación transitoria de host local de [WI-002](../WI-002-configuracion-por-environment/README.md) (AC-009) DEBE sustituirse por esta regla: el host de escucha `SRI_DESCARGAS_HOST` DEBE figurar en `[inbound] allowed_hosts`; si no figura, el arranque DEBE terminar con código 1 y un mensaje en español que nombre la variable y la lista. La coincidencia de dominios por subdominio (BR-03) DEBE aplicarse también a esa lista.
  Casos de prueba: [TC-021](./test-cases/TC-021-ac011-host-de-escucha-en-la-lista-arranca-happy.md) · [TC-022](./test-cases/TC-022-ac011-host-de-escucha-fuera-de-la-lista-error.md) · [TC-023](./test-cases/TC-023-ac011-host-no-local-permitido-si-figura-en-la-lista-limite.md)
- **AC-012 (Mantenibilidad):** El host, el puerto y la ruta del archivo de lista blanca NO DEBEN tener valores por defecto en el código: DEBEN definirse en el archivo `.env.<ambiente>` (`.env.dev`, `.env.qa` o `.env.prod`, en la raíz del repositorio), elegido con `SRI_DESCARGAS_ENV` (por defecto `dev`). La precedencia DEBE ser: argumento `--port`, variable de entorno del proceso, `.env` local y `.env.<ambiente>`. Un ambiente desconocido, un archivo de ambiente ausente o una variable obligatoria sin definir DEBEN terminar el arranque con código 1 y un mensaje en español que nombre la variable o el archivo.
  Casos de prueba: [TC-024](./test-cases/TC-024-ac012-ambiente-por-defecto-es-dev-happy.md) · [TC-025](./test-cases/TC-025-ac012-ambiente-qa-o-prod-por-variable-happy.md) · [TC-026](./test-cases/TC-026-ac012-ambiente-desconocido-o-archivo-ausente-error.md) · [TC-027](./test-cases/TC-027-ac012-variable-obligatoria-sin-definir-error.md) · [TC-028](./test-cases/TC-028-ac012-sin-valores-por-defecto-en-el-codigo-happy.md)
- **AC-013 (Seguridad):** `.env.dev`, `.env.qa` y `.env.prod` DEBEN estar versionados, sin secretos, y documentar cada variable `SRI_DESCARGAS_*` con un comentario; `.env.ejemplo` DEBE reemplazarse por ellos, las credenciales de laboratorio DEBEN pasar a la plantilla `.env.laboratorio.ejemplo` y `.env` DEBE seguir ignorado por git.
  Casos de prueba: [TC-029](./test-cases/TC-029-ac013-archivos-env-versionados-sin-secretos-happy.md)

## Archivos afectados

```text
App-Contable/
├── config/
│   └── + allowlist.toml                      # listas [cors], [inbound] y [outbound], editable y versionada
├── src/sri_descargas/
│   ├── application/ports/
│   │   └── + allowlist_provider.py           # puerto de lectura de la lista blanca
│   ├── domain/
│   │   ├── + allowlist.py                    # reglas de coincidencia de orígenes, hosts y dominios
│   │   └── enums/~ error_code_enum.py        # + HOST_NOT_ALLOWED
│   ├── infrastructure/
│   │   ├── config/
│   │   │   ├── + toml_allowlist_provider.py  # adaptador que lee y valida el TOML
│   │   │   └── ~ app_settings.py             # reemplaza la validación transitoria de host local
│   │   └── http/
│   │       └── + guarded_http_client.py      # cliente httpx que aplica OutboundUrlGuard
│   ├── interfaces/api/
│   │   ├── ~ app.py                          # registra CORS y hosts de confianza
│   │   └── ~ errors.py                       # respuesta HOST_NOT_ALLOWED con el formato único
│   └── ~ __main__.py                         # carga la lista y sale con código 1 si es inválida
├── tests/unit/
│   ├── + test_allowlist.py                   # coincidencia, validación y errores de archivo
│   ├── + test_outbound_url_guard.py          # guardián y cliente httpx con respx
│   └── ~ test_app_settings.py                # host de escucha contra allowed_hosts
├── tests/integration/
│   └── + test_api_allowlist.py               # CORS y host rechazado vía TestClient
├── scripts/arch/checks/
│   └── ~ security.py · api.py                # validan los nuevos criterios
└── docs/
    ├── adr/ + ADR-011-lista-blanca-cors-hosts-dominios.md
    ├── standards/ ~ security.md · api.md
    └── manual-api/README.md · architecture/api-descargas/   # ~ listas y errores
```

## Plan de implementación

- [x] **IT-01** — Definir el puerto `AllowlistProvider` y las reglas de coincidencia en el dominio.
- [x] **IT-02** — Implementar el adaptador TOML con validación y mensajes de error en español.
- [x] **IT-03** — Crear `config/allowlist.<ambiente>.toml` con valores por defecto seguros y comentarios de uso.
- [x] **IT-04** — Registrar CORS y hosts de confianza en la aplicación, responder `HOST_NOT_ALLOWED` con el formato único, conectar la carga en `__main__` y sustituir la validación transitoria de host local por `allowed_hosts` (AC-011).
- [x] **IT-05** — Crear `OutboundUrlGuard` y el cliente `httpx` que lo aplica, registrando los bloqueos con el logger estándar.
- [x] **IT-06** — Registrar ADR-011 y actualizar los estándares `security` y `api` con sus validaciones.
- [x] **IT-07** — Actualizar el manual de la API (incluido el código `HOST_NOT_ALLOWED`), el contrato técnico y el OpenAPI.
- [x] **IT-08** — Ejecutar la batería completa.
- [x] **IT-09** — Quitar los valores por defecto de host, puerto y archivo de lista blanca de `app_settings.py` y cargarlos de `.env.<ambiente>` según `SRI_DESCARGAS_ENV`.
- [x] **IT-10** — Crear `.env.dev`, `.env.qa`, `.env.prod` y `.env.laboratorio.ejemplo`, reemplazar `.env.ejemplo` y dividir la lista blanca en `config/allowlist.dev.toml`, `.qa.toml` y `.prod.toml` (CORS de dev con `http://127.0.0.1:3000` y comentario).
- [x] **IT-11** — Actualizar ADR-010, los estándares, las guías, el manual y las pruebas; ejecutar la batería completa.

## Observaciones

- **Ampliación del 2026-11-16 (archivos por ambiente):** por decisión del usuario, los valores por defecto de host y puerto salen del código y viven en `.env.dev`, `.env.qa` y `.env.prod` (raíz del repositorio, sin secretos), y cada ambiente tiene su propia lista blanca. Esto enmienda AC-002, AC-004 y AC-005 de [WI-002](../WI-002-configuracion-por-environment/README.md) y ADR-010: sus casos TC-005, TC-009 y TC-010 quedan por revisar con `/test-define`.
- **Valores de qa y prod:** se crean con host `127.0.0.1`, puerto `8765` y CORS vacío; deben ajustarse al desplegar (dominio del front de cada ambiente).
- **WI-002 integrado:** [WI-002](../WI-002-configuracion-por-environment/README.md) ya está en `main`. Este WI reemplaza su validación transitoria de host local (AC-009 de WI-002) por `allowed_hosts` (AC-011), y los casos TC-016 y TC-017 de WI-002 deberán revisarse con `/test-define` al implementar.
- **ADR-011** en `Proposed` ([ADR-011](../../../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md)): los dominios salientes viven solo en `allowlist.toml`. Deben pasar a `Accepted` al integrar el trabajo.
- **Criterios emitidos con verificación `Pending`:** `security/CR-005`, `security/CR-006`, `api/CR-008` y `api/CR-009`. Sus fitness functions se escriben al implementar este WI.
- **Ajuste de `security/CR-004`:** su requisito ya remite los dominios a `allowlist.toml`; al implementar, el check debe dejar de tratar el dominio como parte de `portal_selectors.py`.
- **Decisiones del usuario (2026-11-16):** el host rechazado responde `HOST_NOT_ALLOWED` (HTTP 400) con el formato único de error; los adaptadores del SRI aún no existen, así que AC-003 se verifica con el guardián y un cliente `httpx`; valores por defecto: dominios `cel.sri.gob.ec` y `srienlinea.sri.gob.ec`, orígenes CORS vacíos.
- **Límite de la lista de hosts:** la cabecera `Host` la puede escribir cualquier cliente, así que `allowed_hosts` no protege por sí sola contra el acceso desde la red; la protección real es que el host de escucha figure en la lista (AC-011).
- **Bitácora:** el bloqueo de URLs se registra con el logger estándar hasta que se implemente la bitácora mensual de ADR-005.
- **Casos de prueba:** TC-001 a TC-023 de este WI cubren lo específico; TC-025 a TC-031 de US-001 cubren el comportamiento básico de AC-001, AC-002 y AC-006.
