---
name: Estándares de seguridad
domain: security
status: Active
last_update: 2026-11-16
source_adrs: [ADR-001, ADR-011]
tags: [seguridad, credenciales, secretos, lopdp, captcha, portal-sri, detect-secrets, allowlist, dominios]
---

# Estándares de seguridad

Reglas para proteger las credenciales del SRI y los datos personales de los contribuyentes (LOPDP), y
para automatizar el portal SRI en Línea de forma legítima y mantenible.

Comando de verificación (desde la raíz del repositorio):

```powershell
.venv\Scripts\python.exe scripts\arch\verify.py security
```

## Credenciales y secretos
**ID:** credenciales
**Estado:** Active

El repositorio **NO DEBE** contener credenciales ni secretos (contraseñas del SRI, tokens, llaves). Antes
de cada commit, detect-secrets **DEBE** ejecutarse mediante pre-commit contra la línea base
[`.secrets.baseline`](../../.secrets.baseline). Las credenciales del SRI **DEBEN** usarse solo en el equipo
del cliente: **NO DEBEN** enviarse a servidores propios ni de terceros (salvo al propio SRI), y **NO
DEBEN** escribirse en logs, archivos de salida ni mensajes de error. Esto último se revisa manualmente en
code review.

### Excepciones
Valores de ejemplo evidentemente falsos en documentación o pruebas, marcados en la línea base con
`detect-secrets audit`.

## Datos fuera del control de versiones
**ID:** datos-ignorados
**Estado:** Active

[`.gitignore`](../../.gitignore) **DEBE** excluir `.env`, `.sdd-devkit/.env`, `datos/` y
`tests/laboratorios/**/salida/`, donde se guardan credenciales y comprobantes reales.

### Excepciones
Ninguna.

## Sin resolución automática de captcha
**ID:** sin-captcha-automatico
**Estado:** Active

Si el portal muestra un captcha, **DEBE** resolverlo el usuario en la ventana visible del navegador.
**NO DEBEN** usarse librerías ni servicios de resolución de captcha (2Captcha, Anti-Captcha, CapSolver,
CapMonster, etc.): ni como dependencia declarada ni como importación (regla Ruff `TID251`).

### Excepciones
Ninguna.

## Selectores del portal centralizados
**ID:** selectores-centralizados
**Estado:** Active

Las URLs de SRI en Línea y los selectores de Playwright (`fill`, `click`, `locator`, `get_by_*`…)
**DEBEN** estar definidos en un único módulo,
`src/sri_descargas/infrastructure/sri_portal/portal_selectors.py`, para que un cambio del portal se
corrija en un solo lugar (y más adelante se pueda pasar a recetas remotas). El resto del adaptador
**DEBE** referenciarlos por nombre. Los dominios permitidos **NO** se definen aquí sino en
[`config/allowlist.toml`](../../config/allowlist.toml) (ver «Lista blanca de acceso»). Mientras el módulo no exista, el criterio se reporta solo como aviso.

### Excepciones
Laboratorios de `tests/laboratorios/`, que no son código de producción.

## Lista blanca de acceso
**ID:** lista-blanca-acceso
**Estado:** Active

Los orígenes CORS, los hosts entrantes y los dominios salientes permitidos **DEBEN** definirse únicamente en
[`config/allowlist.toml`](../../config/allowlist.toml), versionado, con las secciones `[cors]`, `[inbound]` y
`[outbound]`. Lo que no figure en la lista **DEBE** bloquearse; la lista de orígenes vacía **NO DEBE**
permitir ninguno y el valor `*` **NO DEBE** aceptarse. Los dominios salientes **NO DEBEN** escribirse en el
código fuente fuera de la clase que lee el archivo. Mientras el archivo no exista, los criterios se reportan
solo como aviso.

### Excepciones
Laboratorios de `tests/laboratorios/` y valores de prueba en `tests/`.

## Criterios de cumplimiento

| ID | Requisito | Descripción | Automatizable | Enfoque | Verificación |
|----|-----------|-------------|---------------|---------|--------------|
| CR-001 | credenciales | El repositorio **NO DEBE** contener secretos: detect-secrets **DEBE** estar activo en pre-commit con línea base | yes | bloqueante | [checks/security.py](../../scripts/arch/checks/security.py) |
| CR-002 | datos-ignorados | `.gitignore` **DEBE** contener `.env`, `.sdd-devkit/.env`, `datos/` y `tests/laboratorios/**/salida/` | yes | bloqueante | [checks/security.py](../../scripts/arch/checks/security.py) |
| CR-003 | sin-captcha-automatico | **NO DEBE** declararse ni importarse ninguna librería de resolución de captcha (0 coincidencias) | yes | bloqueante | [checks/security.py](../../scripts/arch/checks/security.py) |
| CR-004 | selectores-centralizados | Las URLs y selectores del portal **DEBEN** aparecer solo en `portal_selectors.py` (0 archivos fuera de él) | yes | warning | [checks/security.py](../../scripts/arch/checks/security.py) |
| CR-005 | lista-blanca-acceso | `config/allowlist.toml` **DEBE** existir, versionado, con las secciones `[cors]`, `[inbound]` y `[outbound]`, sin el valor `*` | yes | bloqueante | Pending |
| CR-006 | lista-blanca-acceso | Los dominios permitidos **NO DEBEN** aparecer en `src/` fuera del adaptador que lee la lista (0 archivos) | yes | warning | Pending |

## Referencias

- [ADR-001: Estrategia de obtención de comprobantes del SRI](../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) — origen de `CR-001` a `CR-004`.
- [ADR-011: Lista blanca editable de orígenes CORS, hosts entrantes y dominios salientes](../adr/ADR-011-lista-blanca-cors-hosts-dominios.md) — origen de `CR-005` y `CR-006`.
- [Estándares de pruebas](testing.md) — anonimización de fixtures (`testing/CR-009`).
- [Runner de validaciones de arquitectura](../../scripts/arch/README.md)
- [detect-secrets](https://github.com/Yelp/detect-secrets) · [Ruff — banned-api](https://docs.astral.sh/ruff/rules/banned-api/)
