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
en variables de entorno o en un archivo `.env` en la raíz, y **DEBEN** cargarse en un único lugar con
`pydantic-settings`; ningún otro módulo **DEBE** repetirlos como literales. La precedencia es: argumento
de línea de comandos, variable de entorno, `.env` y valor por defecto. La plantilla `.env.ejemplo`
**DEBE** versionarse y documentar cada variable con su valor por defecto; el `.env` real **NO DEBE**
versionarse.

### Excepciones
La versión del paquete (`__version__`) no es configuración de despliegue. Las credenciales de laboratorio
(`SRI_USUARIO`, `SRI_CLAVE`) siguen en `%USERPROFILE%\.app-contable\.env` y no se mezclan con la
configuración del motor.

## Criterios de cumplimiento

| ID | Requisito | Descripción | Automatizable | Enfoque | Verificación |
|----|-----------|-------------|---------------|---------|--------------|
| CR-001 | versiones-congeladas | El 100 % de las dependencias de producción **DEBE** estar en `requirements.txt` con `==` y dentro de su rango | yes | bloqueante | [checks/devops.py](../../scripts/arch/checks/devops.py) |
| CR-002 | versiones-congeladas | El 100 % de las dependencias de producción y desarrollo **DEBE** estar en `requirements-dev.txt` con `==` y dentro de su rango | yes | bloqueante | [checks/devops.py](../../scripts/arch/checks/devops.py) |
| CR-003 | configuracion-por-entorno | El host y el puerto por defecto **DEBEN** aparecer como literales solo en la clase de configuración de `src/` | yes | bloqueante | Pending |
| CR-004 | configuracion-por-entorno | `.env.ejemplo` **DEBE** documentar cada variable `SRI_DESCARGAS_*` declarada en la clase de configuración | yes | bloqueante | Pending |

## Referencias

- [ADR-003: Stack Python 3.12 con pip, venv y pyproject.toml](../adr/ADR-003-stack-python-pip-venv.md) — origen de `CR-001` y `CR-002`.
- [ADR-010: Estructura por tipo de archivo y configuración por entorno](../adr/ADR-010-estructura-por-tipo-de-archivo-y-configuracion-por-entorno.md) — origen de `CR-003` y `CR-004`.
- [Runner de validaciones de arquitectura](../../scripts/arch/README.md)
- [packaging — especificadores de versión](https://packaging.pypa.io/en/stable/specifiers.html)
