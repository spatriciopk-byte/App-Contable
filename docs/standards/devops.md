---
name: Estándares de dependencias y entorno
domain: devops
status: Active
last_update: 2026-11-13
source_adrs: [ADR-003]
tags: [python, pip, venv, dependencias, requirements, reproducibilidad]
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

## Criterios de cumplimiento

| ID | Requisito | Descripción | Automatizable | Enfoque | Verificación |
|----|-----------|-------------|---------------|---------|--------------|
| CR-001 | versiones-congeladas | El 100 % de las dependencias de producción **DEBE** estar en `requirements.txt` con `==` y dentro de su rango | yes | bloqueante | [checks/devops.py](../../scripts/arch/checks/devops.py) |
| CR-002 | versiones-congeladas | El 100 % de las dependencias de producción y desarrollo **DEBE** estar en `requirements-dev.txt` con `==` y dentro de su rango | yes | bloqueante | [checks/devops.py](../../scripts/arch/checks/devops.py) |

## Referencias

- [ADR-003: Stack Python 3.12 con pip, venv y pyproject.toml](../adr/ADR-003-stack-python-pip-venv.md) — origen de `CR-001` y `CR-002`.
- [Runner de validaciones de arquitectura](../../scripts/arch/README.md)
- [packaging — especificadores de versión](https://packaging.pypa.io/en/stable/specifiers.html)
