---
name: Estándares de arquitectura
domain: architecture
status: Active
last_update: 2026-11-16
source_adrs: [ADR-002, ADR-007, ADR-010]
tags: [arquitectura, hexagonal, capas, dependencias, import-linter, ruff, reutilizacion, extensibilidad, pylint]
---

# Estándares de arquitectura

Reglas de estructura y dependencias del código de producción en
[`src/sri_descargas/`](../../src/sri_descargas/__init__.py). La configuración de las herramientas vive en
[`pyproject.toml`](../../pyproject.toml).

Comando de verificación (desde la raíz del repositorio):

```powershell
.venv\Scripts\python.exe scripts\arch\verify.py architecture
```

## Dominio aislado
**ID:** dominio-aislado
**Estado:** Active

La capa `sri_descargas.domain` contiene solo las reglas del negocio tributario (clave de acceso,
comprobante, períodos). **NO DEBE** importar de `application`, `infrastructure` ni `interfaces`, y **NO
DEBE** importar librerías de terceros (`httpx`, `lxml`, `playwright` ni ninguna otra): solo la biblioteca
estándar de Python. Las capas externas **DEBERÍAN** depender solo hacia adentro
(`interfaces` → `infrastructure` → `application` → `domain`). Al añadir una dependencia de producción
nueva, **DEBE** agregarse a `forbidden_modules` del contrato `dominio-aislado` de import-linter.

### Excepciones
Ninguna.

## Código de producción independiente de las pruebas
**ID:** src-sin-pruebas
**Estado:** Active

Ningún módulo de `src/` **DEBE** importar de `tests/`, incluidos los laboratorios de
[`tests/laboratorios/`](../../tests/laboratorios/README.md). Lo aprendido en un laboratorio se reescribe
en `src/` con pruebas. La prohibición se aplica con la regla `TID251` (banned-api) de Ruff.

### Excepciones
Ninguna.

## Reutilización de código
**ID:** reutilizacion
**Estado:** Active

Antes de crear una función, clase o utilidad, **DEBE** buscarse en el repositorio si ya existe una
equivalente y **DEBE** reutilizarse o generalizarse; **NO DEBE** copiarse ni reescribirse. El código de
`src/` **NO DEBE** contener bloques idénticos de 6 o más líneas: un bloque repetido **DEBE** extraerse a una
función o clase común.

### Excepciones
Los laboratorios y las pruebas (`tests/`) quedan fuera de la medición de duplicados. Un bloque duplicado
PUEDE mantenerse si extraerlo acoplaría capas que el estándar `dominio-aislado` separa; **DEBE** quedar
justificado en un comentario en español.

## Extensibilidad
**ID:** extensibilidad
**Estado:** Active

Las funciones, clases y módulos **DEBEN** diseñarse abiertos a la extensión y cerrados a la modificación:
los puntos de variación (tipos de comprobante, validadores de token, adaptadores del portal y del web
service, formatos de salida) **DEBEN** modelarse con puertos (protocolos o clases base), inyección de
dependencias o registros, de modo que un caso nuevo se agregue sin editar el código existente. **NO
DEBERÍAN** usarse cadenas de `if/elif` por tipo; una función **NO DEBE** superar complejidad ciclomática 10.

### Excepciones
Una verificación simple de dos casos fijos y estables (p. ej. cédula de 10 dígitos o RUC de 13) PUEDE
resolverse con un condicional.

## Estructura por tipo de archivo
**ID:** estructura-por-tipo
**Estado:** Active

Cada tipo de archivo del código de producción **DEBE** vivir en una carpeta propia dentro de su capa y
su nombre **DEBE** terminar en un sufijo que diga qué contiene. Todo enum (`Enum`, `StrEnum` o `IntEnum`)
**DEBE** estar en una carpeta `enums/` y en un archivo `<contenido>_enum.py`, por ejemplo
`domain/enums/error_code_enum.py`. Los demás tipos siguen el mismo patrón cuando existan (`utils/` con
`*_util.py`, etc.); la carpeta se crea con el primer archivo de su tipo. Los nombres van en inglés, en
`snake_case` y sin guiones.

### Excepciones
Los laboratorios existentes (`LAB-001` a `LAB-003`) no se modifican.

## Criterios de cumplimiento

| ID | Requisito | Descripción | Automatizable | Enfoque | Verificación |
|----|-----------|-------------|---------------|---------|--------------|
| CR-001 | dominio-aislado | `sri_descargas.domain` **NO DEBE** importar de otras capas ni de librerías de terceros (0 importaciones prohibidas) | yes | bloqueante | [checks/architecture.py](../../scripts/arch/checks/architecture.py) |
| CR-002 | src-sin-pruebas | Ningún módulo de `src/` **DEBE** importar de `tests/` (regla Ruff `TID251` activa con `tests` prohibido) | yes | bloqueante | [checks/architecture.py](../../scripts/arch/checks/architecture.py) |
| CR-003 | reutilizacion | `src/` **NO DEBE** contener bloques de código duplicados de 6 o más líneas (pylint `duplicate-code`, 0 mensajes) | yes | bloqueante | [checks/architecture.py](../../scripts/arch/checks/architecture.py) |
| CR-004 | extensibilidad | Ruff **DEBE** tener activa la regla `C90` con `max-complexity` ≤ 10 y no reportar errores | yes | bloqueante | [checks/architecture.py](../../scripts/arch/checks/architecture.py) |
| CR-005 | reutilizacion | Antes de crear código nuevo **DEBE** buscarse si ya existe uno equivalente y reutilizarse (revisión de código) | no | warning | Pending |
| CR-006 | extensibilidad | Los puntos de variación **DEBEN** extenderse por puerto, inyección o registro y no por `if/elif` por tipo (revisión de código) | no | warning | Pending |
| CR-007 | estructura-por-tipo | Todo enum de `src/` **DEBE** estar en una carpeta `enums/` y en un archivo `*_enum.py` (verificación con `ast`) | yes | bloqueante | [checks/architecture.py](../../scripts/arch/checks/architecture.py) |

## Referencias

- [ADR-002: Arquitectura hexagonal (puertos y adaptadores)](../adr/ADR-002-arquitectura-hexagonal.md) — origen de `CR-001` y `CR-002`.
- [Estándares de pruebas](testing.md) — `testing/CR-012` cubre el caso particular de los laboratorios.
- [ADR-007: Reutilización de código y diseño abierto a la extensión](../adr/ADR-007-reutilizacion-y-extensibilidad.md) — origen de `CR-003` a `CR-006`.
- [Runner de validaciones de arquitectura](../../scripts/arch/README.md)
- [import-linter](https://import-linter.readthedocs.io/) · [pylint](https://pylint.readthedocs.io/) · [Ruff — banned-api](https://docs.astral.sh/ruff/rules/banned-api/)
