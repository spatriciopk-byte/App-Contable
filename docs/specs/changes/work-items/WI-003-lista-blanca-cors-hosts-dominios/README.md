---
id: WI-003
type: work-item
status: Draft
kind: security-update
repository: App-Contable
assignee: "Patricio"
---
# WI-003: Lista blanca editable de orígenes CORS, hosts entrantes y dominios salientes

## Descripción

Hoy el motor no controla qué orígenes web pueden llamar a su API, qué valores de cabecera `Host` acepta ni a qué dominios se conecta. Se quiere un archivo de lista blanca, versionado y editable (`config/allowlist.toml`), con tres listas independientes a las que se pueda agregar o quitar entradas sin tocar código: orígenes CORS permitidos, hosts permitidos en las peticiones entrantes y dominios permitidos en las conexiones salientes. Todo lo que no figure en la lista se bloquea.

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
- **AC-002 (Seguridad):** La API DEBE rechazar con un error (HTTP 400) toda petición cuya cabecera `Host` no figure en `[inbound] allowed_hosts`.
- **AC-003 (Seguridad):** Los adaptadores `sri_portal` y `sri_web_service` DEBEN validar cada URL contra `[outbound] allowed_domains` antes de conectarse; una URL no permitida DEBE bloquearse, registrarse en la bitácora y no producir ninguna conexión.
- **AC-004 (Mantenibilidad):** Agregar o quitar una entrada de cualquiera de las tres listas DEBE requerir solo editar `config/allowlist.toml` y reiniciar el motor, sin cambios de código.
- **AC-005 (Mantenibilidad):** El archivo se DEBE leer mediante un puerto en `application/ports` y un adaptador en `infrastructure/config`, sin que `domain` ni `application` importen la lectura del TOML.
- **AC-006 (Fiabilidad):** Un archivo ausente, con TOML inválido, con tipos incorrectos, con entradas vacías o con el valor `*` DEBE terminar el arranque con código de salida 1 y un mensaje en español que nombre la sección y la clave, sin iniciar el servidor.
- **AC-007 (Seguridad):** `config/allowlist.toml` DEBE estar versionado con valores por defecto seguros: orígenes CORS vacíos, hosts `127.0.0.1` y `localhost`, y dominios salientes solo los del SRI; y cada lista DEBE llevar comentarios que expliquen cómo editarla.
- **AC-008 (Mantenibilidad):** El manual de la API, el contrato técnico y el OpenAPI DEBEN documentar las tres listas, el comportamiento de CORS y el error por host no permitido.
- **AC-009 (Mantenibilidad):** ADR-011 DEBE registrar la decisión, y los estándares `security` y `api` DEBEN incorporar los criterios verificables correspondientes, con su validación en `scripts/arch/checks/`.
- **AC-010 (Fiabilidad):** Las pruebas, Ruff, mypy, import-linter y `scripts/arch/verify.py` DEBEN pasar, con cobertura mínima del 80 %.

## Archivos afectados

```text
App-Contable/
├── config/
│   └── + allowlist.toml                      # listas [cors], [inbound] y [outbound], editable y versionada
├── src/sri_descargas/
│   ├── application/ports/
│   │   └── + allowlist_provider.py           # puerto de lectura de la lista blanca
│   ├── domain/
│   │   └── + allowlist.py                    # reglas de coincidencia de orígenes, hosts y dominios
│   ├── infrastructure/
│   │   ├── config/
│   │   │   └── + toml_allowlist_provider.py  # adaptador que lee y valida el TOML
│   │   ├── sri_portal/                       # ~ valida la URL antes de conectarse
│   │   └── sri_web_service/                  # ~ valida la URL antes de conectarse
│   ├── interfaces/api/
│   │   └── ~ app.py                          # registra CORS y hosts de confianza
│   └── ~ __main__.py                         # carga la lista y sale con código 1 si es inválida
├── tests/unit/
│   └── + test_allowlist.py                   # coincidencia, validación y errores de archivo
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

- [ ] **IT-01** — Definir el puerto `AllowlistProvider` y las reglas de coincidencia en el dominio.
- [ ] **IT-02** — Implementar el adaptador TOML con validación y mensajes de error en español.
- [ ] **IT-03** — Crear `config/allowlist.toml` con valores por defecto seguros y comentarios de uso.
- [ ] **IT-04** — Registrar CORS y hosts de confianza en la aplicación y conectar la carga en `__main__`.
- [ ] **IT-05** — Validar las URLs salientes en los adaptadores del SRI y registrar los bloqueos en la bitácora.
- [ ] **IT-06** — Registrar ADR-011 y actualizar los estándares `security` y `api` con sus validaciones.
- [ ] **IT-07** — Actualizar el manual de la API, el contrato técnico y el OpenAPI.
- [ ] **IT-08** — Ejecutar la batería completa.

## Observaciones

- **Dependencia bloqueante:** [WI-002](../WI-002-configuracion-por-environment/README.md) (ya en `Ready`) debe estar integrado primero. Este WI reemplaza su validación transitoria de host local (AC-009 de WI-002) por la lista `allowed_hosts`.
- **ADR-011** ya registrado en `Proposed` ([ADR-011](../../../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md)): los dominios salientes viven solo en `allowlist.toml`. Deben pasar a `Accepted` al integrar el trabajo.
- **Criterios emitidos con verificación `Pending`:** `security/CR-005`, `security/CR-006`, `api/CR-008` y `api/CR-009`. Sus fitness functions se escriben al implementar este WI (y hasta entonces el runner no las ejecuta).
- **Ajuste de `security/CR-004`:** su requisito ya remite los dominios a `allowlist.toml`; al implementar, el check debe dejar de tratar el dominio como parte de `portal_selectors.py`.
- **Sin definir:** los dominios exactos del web service de autorización del SRI y los orígenes CORS iniciales (hoy se asume la lista vacía) deben confirmarse con el usuario.
- **Dependencia de bitácora:** el registro de bloqueos usa la bitácora mensual de ADR-005; si aún no está implementada, el bloqueo se registra con el logger estándar hasta entonces.
