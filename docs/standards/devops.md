---
name: Estándares de dependencias y entorno
domain: devops
status: Active
last_update: 2026-11-16
source_adrs: [ADR-003, ADR-010]
tags: [python, pip, venv, dependencias, requirements, reproducibilidad, entorno, env]
---

# Estándares de dependencias y entorno

Reglas para que cualquier equipo (y el ejecutable del cliente) use exactamente las mismas versiones de
las dependencias. Las dependencias se declaran con rangos en [`pyproject.toml`](../../pyproject.toml) y se
congelan en [`requirements.txt`](../../requirements.txt) (producción) y
[`requirements-dev.txt`](../../requirements-dev.txt) (desarrollo).

Comando de verificación (desde la raíz del repositorio):

```powershell
.venv\Scripts\python.exe scripts\arch\verify.py devops
```

## Versiones congeladas
**ID:** versiones-congeladas
**Estado:** Active

Cada dependencia de producción declarada en `[project] dependencies` **DEBE** figurar en
`requirements.txt` con versión exacta (`==`) que cumpla su rango. Cada dependencia de producción y de
desarrollo (`[project.optional-dependencies] dev`) **DEBE** figurar en `requirements-dev.txt` con versión
exacta que cumpla su rango. Al añadir o actualizar una dependencia **DEBEN** actualizarse los tres
archivos en el mismo cambio (`pip freeze --exclude-editable` para `requirements-dev.txt`).

### Excepciones
Ninguna.

## Configuración por entorno
**ID:** configuracion-por-entorno
**Estado:** Active

Los valores fijos de configuración (host, puerto y las carpetas de destino y de logs) **DEBEN** definirse
en los archivos `.env.dev`, `.env.qa` y `.env.prod` de la raíz (elegidos con `SRI_DESCARGAS_ENV`, definida en el
archivo `ambiente.env` o en el entorno, sin valor por defecto en el código), y **DEBEN** cargarse en un único lugar con `pydantic-settings`; ningún módulo de `src/` **DEBE**
escribir esos valores como literales ni como valores por defecto. La precedencia es: argumento de línea de
comandos, variable de entorno, `.env` local y `.env.<ambiente>`. Los tres archivos de ambiente **DEBEN**
versionarse sin secretos y documentar cada variable `SRI_DESCARGAS_*`; el `.env` local **NO DEBE** versionarse.

### Excepciones
La versión del paquete (`__version__`) no es configuración de despliegue. Las credenciales de laboratorio
(`SRI_USUARIO`, `SRI_CLAVE`) siguen en `%USERPROFILE%\.app-contable\.env` (plantilla
`.env.laboratorio.ejemplo`) y no se mezclan con la configuración del motor.

## Criterios de cumplimiento

| ID | Requisito | Descripción | Automatizable | Enfoque | Verificación |
|----|-----------|-------------|---------------|---------|--------------|
| CR-001 | versiones-congeladas | El 100 % de las dependencias de producción **DEBE** estar en `requirements.txt` con `==` y dentro de su rango | yes | bloqueante | [checks/devops.py](../../scripts/arch/checks/devops.py) |
| CR-002 | versiones-congeladas | El 100 % de las dependencias de producción y desarrollo **DEBE** estar en `requirements-dev.txt` con `==` y dentro de su rango | yes | bloqueante | [checks/devops.py](../../scripts/arch/checks/devops.py) |
| CR-003 | configuracion-por-entorno | Los valores de host, puerto y lista blanca de `.env.dev` **NO DEBEN** aparecer como literales en `src/` (0 archivos) | yes | bloqueante | [checks/devops.py](../../scripts/arch/checks/devops.py) |
| CR-004 | configuracion-por-entorno | `.env.dev`, `.env.qa` y `.env.prod` **DEBEN** definir y documentar cada variable obligatoria de la clase de configuración | yes | bloqueante | [checks/devops.py](../../scripts/arch/checks/devops.py) |

## Referencias

- [ADR-003: Stack Python 3.12 con pip, venv y pyproject.toml](../adr/ADR-003-stack-python-pip-venv.md) — origen de `CR-001` y `CR-002`.
- [ADR-010: Estructura por tipo de archivo y configuración por entorno](../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md) — origen de `CR-003` y `CR-004`.
- [Runner de validaciones de arquitectura](../../scripts/arch/README.md)
- [packaging — especificadores de versión](https://packaging.pypa.io/en/stable/specifiers.html)
