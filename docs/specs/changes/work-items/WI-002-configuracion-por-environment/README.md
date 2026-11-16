---
id: WI-002
type: work-item
status: Ready
kind: refactor
repository: App-Contable
assignee: "Patricio"
---
# WI-002: Cargar los valores fijos desde variables de entorno (`.env`)

## Descripción

Los valores fijos de arranque están escritos en el código: el host `127.0.0.1` y el puerto `8765` en `interfaces/api/settings.py`, y sus nombres repetidos en mensajes y descripciones. Se quiere que estos valores se definan en el environment (variables de entorno y un archivo `.env`) y se carguen al arrancar, de modo que cambiar uno sea editar el `.env` y no el código.

## Contexto

El host hoy es fijo y no configurable por diseño: [NFR-007 del SRS-001](../../requirements/SRS-001-descarga-comprobantes-recibidos/README.md), AC-001 de [US-001](../../user-stories/US-001-api-local-token-errores/README.md) y [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md) exigen que la API escuche solo en `127.0.0.1`. Se decidió que el host también se lea del environment, así que esa regla cambia y debe quedar documentada antes de implementar (ver Observaciones).

## Fuera de alcance

- Reorganizar enum y nombres de archivo: es [WI-001](../WI-001-reorganizar-enums-por-carpeta-y-sufijo/README.md).
- La versión del paquete (`__version__`): es metadato del paquete, no configuración de despliegue.
- Las carpetas de destino y de logs: las introduce [US-002](../../user-stories/US-002-crear-consultar-trabajos-descarga/README.md) y usarán esta misma carga de configuración.
- Las credenciales de laboratorio (`SRI_USUARIO`, `SRI_CLAVE`): siguen en `%USERPROFILE%\.app-contable\.env` y no se mezclan con la configuración del motor.

## Reglas de negocio

- **BR-01:** El `.env` real NO DEBE versionarse; solo se versiona la plantilla `.env.ejemplo`. → verificado por AC-005
- **BR-02:** Ningún valor de configuración DEBE registrarse en logs si es un secreto; host y puerto no lo son. → verificado por AC-003

## Dependencias

- `pydantic-settings` — carga tipada de variables de entorno y `.env` (gratuita y de código abierto); se declara en `pyproject.toml`, `requirements.txt` y `requirements-dev.txt`.
- `interfaces/api/settings.py`, `server.py`, `__main__.py` — hoy contienen los valores fijos y los consumen.
- `.env.ejemplo` — hoy solo documenta credenciales de laboratorio.

## Referencias

- **Arquitectura:** [ADR-010](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md) (criterios `devops/CR-003` y `devops/CR-004`, verificación `Pending`), [ADR-006](../../../../adr/ADR-006-api-http-local-fastapi.md); [ADR-009](../../../../adr/ADR-009-documentacion-de-la-api.md) (documentación de la API).
- **Estándares:** [security](../../../../standards/security.md) (`.env` ignorado por git).
- **Documentación:** [manual de la API](../../../../manual-api/README.md).

## Criterios de aceptación

- **AC-001 (Mantenibilidad):** El host y el puerto DEBEN leerse de las variables `SRI_DESCARGAS_HOST` y `SRI_DESCARGAS_PORT`, definidas en el entorno del proceso o en un archivo `.env` en la carpeta desde donde se ejecuta el motor.
  Casos de prueba: [TC-001](./test-cases/TC-001-ac001-valores-desde-dotenv-happy.md) · [TC-002](./test-cases/TC-002-ac001-valores-desde-entorno-del-proceso-happy.md)
- **AC-002 (Mantenibilidad):** La precedencia DEBE ser: argumento `--port`, luego variable de entorno del proceso, luego `.env`, luego el valor por defecto (`127.0.0.1` y `8765`).
  Casos de prueba: [TC-003](./test-cases/TC-003-ac002-argumento-port-prevalece-happy.md) · [TC-004](./test-cases/TC-004-ac002-entorno-prevalece-sobre-dotenv-limite.md) · [TC-005](./test-cases/TC-005-ac002-valores-por-defecto-happy.md)
- **AC-003 (Fiabilidad):** Un puerto fuera de 1 a 65535, no numérico, o un host vacío DEBEN terminar el arranque con código de salida 1 y un mensaje en español que nombre la variable, sin iniciar el servidor.
  Casos de prueba: [TC-006](./test-cases/TC-006-ac003-puerto-no-numerico-error.md) · [TC-007](./test-cases/TC-007-ac003-puerto-limites-1-y-65535-limite.md) · [TC-008](./test-cases/TC-008-ac003-host-vacio-en-dotenv-error.md)
- **AC-004 (Mantenibilidad):** Ningún módulo, salvo la clase de configuración, DEBE contener literales del host ni del puerto por defecto; los mensajes y descripciones DEBEN tomarlos de la configuración.
  Casos de prueba: [TC-009](./test-cases/TC-009-ac004-sin-literales-fuera-de-la-configuracion-happy.md)
- **AC-005 (Seguridad):** `.env.ejemplo` DEBE estar versionado y documentar cada variable del motor con su valor por defecto, y `.env` DEBE seguir ignorado por git.
  Casos de prueba: [TC-010](./test-cases/TC-010-ac005-env-ejemplo-documenta-variables-happy.md) · [TC-011](./test-cases/TC-011-ac005-env-ignorado-por-git-limite.md)
- **AC-006 (Portabilidad):** `pydantic-settings` DEBE declararse en `pyproject.toml`, `requirements.txt` y `requirements-dev.txt`.
  Casos de prueba: [TC-012](./test-cases/TC-012-ac006-pydantic-settings-declarado-happy.md)
- **AC-007 (Mantenibilidad):** El manual de la API, el contrato técnico y el OpenAPI DEBEN describir las variables de entorno, y el SRS-001, US-001 y los casos de prueba afectados DEBEN reflejar la nueva regla del host.
  Casos de prueba: [TC-013](./test-cases/TC-013-ac007-api-documenta-variables-happy.md) · [TC-014](./test-cases/TC-014-ac007-especificaciones-reflejan-regla-host-happy.md)
- **AC-008 (Fiabilidad):** Las pruebas, Ruff, mypy, import-linter y `scripts/arch/verify.py` DEBEN pasar, con cobertura mínima del 80 %.
  Casos de prueba: [TC-015](./test-cases/TC-015-ac008-bateria-de-calidad-completa-happy.md)
- **AC-009 (Seguridad):** Mientras no exista la lista blanca de hosts de [WI-003](../WI-003-lista-blanca-cors-hosts-dominios/README.md), el host DEBE ser `127.0.0.1`, `localhost` o `::1`; cualquier otro valor DEBE terminar el arranque con código de salida 1 y un mensaje en español que nombre `SRI_DESCARGAS_HOST`, sin iniciar el servidor.
  Casos de prueba: [TC-016](./test-cases/TC-016-ac009-hosts-locales-permitidos-happy.md) · [TC-017](./test-cases/TC-017-ac009-host-no-local-rechazado-error.md)

## Archivos afectados

```text
App-Contable/
├── src/sri_descargas/
│   ├── infrastructure/config/
│   │   └── + app_settings.py                 # clase de configuración (pydantic-settings)
│   ├── interfaces/api/
│   │   ├── - settings.py                     # reemplazado por la clase de configuración
│   │   ├── ~ server.py                       # usa la configuración
│   │   └── ~ app.py                          # descripción sin literales fijos
│   └── ~ __main__.py                         # --port sobre la configuración cargada
├── tests/unit/
│   └── ~ test_server_settings.py             # precedencia, validación y mensajes
├── + .env.ejemplo                            # ampliado con las variables del motor
├── ~ pyproject.toml · requirements.txt · requirements-dev.txt   # pydantic-settings
└── docs/manual-api/README.md · docs/architecture/api-descargas/   # ~ variables de entorno
```

## Plan de implementación

- [ ] **IT-01** — Crear la clase de configuración con host y puerto, valores por defecto y validación (incluido el host local de AC-009).
- [ ] **IT-02** — Cargar `.env` y variables de entorno con la precedencia definida y conectar `__main__`, `server` y `app`.
- [ ] **IT-03** — Retirar los literales fijos y actualizar las pruebas existentes de configuración.
- [ ] **IT-04** — Ampliar `.env.ejemplo` y declarar la dependencia en los tres archivos.
- [ ] **IT-05** — Actualizar el manual, el contrato técnico, el OpenAPI, el SRS-001, US-001 y sus casos de prueba.
- [ ] **IT-06** — Ejecutar la batería completa.

## Observaciones

- La regla del host quedó cerrada: [ADR-010](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md) y [ADR-011](../../../../adr/ADR-011-lista-blanca-cors-hosts-dominios.md) (ambos `Proposed`), NFR-007 del SRS-001, AC-001 de US-001 y sus casos TC-001, TC-002 y TC-025 a TC-031 ya reflejan el host configurable.
- La validación de host local de AC-009 es transitoria: [WI-003](../WI-003-lista-blanca-cors-hosts-dominios/README.md) la reemplaza por la lista `allowed_hosts` de `config/allowlist.toml`.
- Sin otros pendientes documentados.
