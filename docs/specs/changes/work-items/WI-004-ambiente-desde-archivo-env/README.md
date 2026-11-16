---
id: WI-004
type: work-item
status: Ready
kind: refactor
repository: App-Contable
assignee: "Patricio"
---
# WI-004: Elegir el ambiente desde el archivo `ambiente.env` y sin valor por defecto en el código

## Descripción

Hoy el ambiente por defecto está escrito en el código (`DEFAULT_ENVIRONMENT = ENVIRONMENTS[0]` en `app_settings.py`) y solo se puede cambiar con la variable de proceso `SRI_DESCARGAS_ENV`. Se quiere que el ambiente se elija con la variable `SRI_DESCARGAS_ENV`, leída del entorno del proceso o del archivo local `ambiente.env`, de modo que cambiar de ambiente sea editar una línea de configuración y nunca tocar código. El código no debe conservar ningún ambiente por defecto.

## Contexto

[WI-002](../WI-002-configuracion-por-environment/README.md) y [WI-003](../WI-003-lista-blanca-cors-hosts-dominios/README.md) movieron host, puerto y lista blanca a `.env.<ambiente>`, pero dejaron el ambiente por omisión en el código. La elección del ambiente se concentra en un único archivo versionado, `ambiente.env`, que se edita para cambiar de ambiente; el entorno del proceso sigue prevaleciendo sobre él. El `.env` local queda solo para sobreescrituras propias de cada equipo.

## Fuera de alcance

- Cambiar los nombres de ambiente válidos (`dev`, `qa`, `prod`) ni el contenido de los archivos `.env.<ambiente>`.
- Reescribir el texto de [ADR-010](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md) (histórico): su mención de «por defecto `dev`» queda superada por este WI y se corrige con `/arch-manage` si el usuario lo decide.
- Cambiar la precedencia de host, puerto y archivo de lista blanca.

## Reglas de negocio

- **BR-01:** El ambiente DEBE resolverse, en este orden, de la variable de entorno del proceso `SRI_DESCARGAS_ENV` y del archivo `ambiente.env`; el código NO DEBE definir ningún ambiente por defecto. → verificado por AC-001, AC-002, AC-003

## Dependencias

- `pydantic-settings` (ya instalada) — lectura de `ambiente.env`; no añade dependencias.
- `infrastructure/config/app_settings.py` — `resolve_environment` y `load_app_settings`.
- [WI-002](../WI-002-configuracion-por-environment/README.md) y [WI-003](../WI-003-lista-blanca-cors-hosts-dominios/README.md) — integrados en `main`.

## Referencias

- **Arquitectura:** [ADR-010](../../../../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md), [ADR-007](../../../../adr/ADR-007-reutilizacion-y-extensibilidad.md).
- **Estándares:** [devops](../../../../standards/devops.md), [security](../../../../standards/security.md).
- **Documentación técnica:** [guía de ejecución](../../../../guia-ejecucion.md), [manual de la API](../../../../manual-api/README.md), [FL-001 ciclo de vida del trabajo](../../../../architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md).

## Criterios de aceptación

- **AC-001 (Mantenibilidad):** El motor DEBE leer `SRI_DESCARGAS_ENV` del archivo `ambiente.env` cuando la variable no está en el entorno del proceso, y cambiar de ambiente DEBE requerir solo editar esa línea, sin cambios de código.
- **AC-002 (Mantenibilidad):** Cuando `SRI_DESCARGAS_ENV` está en el entorno del proceso y en `ambiente.env`, DEBE prevalecer la del proceso.
- **AC-003 (Fiabilidad):** Si `SRI_DESCARGAS_ENV` no está definida ni en el entorno ni en `ambiente.env`, el arranque DEBE terminar con código de salida 1 y un mensaje en español que nombre la variable, indique dónde definirla (`.env` o el entorno) y liste los valores válidos; el código NO DEBE contener ningún ambiente por defecto.
- **AC-004 (Fiabilidad):** Un valor que no sea `dev`, `qa` ni `prod` (sin distinguir mayúsculas ni espacios laterales) DEBE terminar el arranque con código 1 y un mensaje en español que liste los valores válidos.
- **AC-005 (Mantenibilidad):** El repositorio DEBE incluir el archivo versionado `ambiente.env`, único lugar donde se elige el ambiente, con `SRI_DESCARGAS_ENV=dev` y comentarios en español que expliquen los valores posibles; NO DEBE existir una plantilla adicional ni estar ignorado por `.gitignore`.
- **AC-006 (Mantenibilidad):** La guía de ejecución, el manual de la API, el flujo FL-001, el estándar de dependencias y entorno, la docstring del módulo y los encabezados de `.env.dev`, `.env.qa` y `.env.prod` DEBEN reflejar que el ambiente se define en `.env` o en el entorno y que no existe valor por defecto.

## Archivos afectados

```text
App-Contable/
├── + ambiente.env                                        # único lugar donde se elige el ambiente
├── ~ .env.dev / .env.qa / .env.prod                      # encabezado: ya no es "por defecto"
├── ~ src/sri_descargas/infrastructure/config/app_settings.py  # lee el ambiente de ambiente.env, sin por defecto
├── ~ tests/unit/test_app_settings.py                     # pruebas de AC-001 a AC-004
├── ~ docs/guia-ejecucion.md                              # elección del ambiente
├── ~ docs/manual-api/README.md                           # tabla de configuración
├── ~ docs/architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md  # paso de arranque
└── ~ docs/standards/devops.md                            # regla del ambiente
```

## Plan de implementación

- [x] **IT-01** — Escribir las pruebas unitarias en rojo para AC-001 a AC-004
  Cubrir: ambiente desde `ambiente.env`, prioridad del entorno del proceso, ausencia en ambas fuentes y valor inválido.
- [x] **IT-02** — Resolver `SRI_DESCARGAS_ENV` desde el entorno y `ambiente.env`, sin valor por defecto
  Eliminar `DEFAULT_ENVIRONMENT`; reutilizar `pydantic-settings` para leer `ambiente.env`; mensaje de ausencia en español.
- [x] **IT-03** — Añadir `ambiente.env` (versionado) y actualizar los encabezados de `.env.dev`, `.env.qa` y `.env.prod`
- [x] **IT-04** — Actualizar la docstring del módulo, la guía de ejecución, el manual de la API, FL-001 y el estándar devops
- [x] **IT-05** — Ejecutar pruebas, Ruff, mypy y `scripts\arch\verify.py`; todo debe pasar
