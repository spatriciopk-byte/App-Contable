---
name: Estándares de estilo de código
domain: coding-style
status: Active
last_update: 2026-11-16
source_adrs: []
tags: [coding-style, naming, module-summary, python, pep8, ruff, mypy, docstrings, pre-commit, conventional-commits]
---

# Estándares de estilo de código

Reglas de nomenclatura, idioma, documentación, tipado, linter, formato, ganchos de pre-commit y mensajes
de commit para todo el código Python del repositorio, en especial el paquete
[`src/sri_descargas/`](../../src/sri_descargas/__init__.py) y sus pruebas en [`tests/`](../../tests/).
La configuración de las herramientas vive en [`pyproject.toml`](../../pyproject.toml) y
[`.pre-commit-config.yaml`](../../.pre-commit-config.yaml).

Comandos de verificación (desde la raíz del repositorio):

```powershell
.venv\Scripts\ruff.exe check .
.venv\Scripts\ruff.exe format --check .
.venv\Scripts\mypy.exe
```

## Nomenclatura
**ID:** nomenclatura
**Estado:** Active

Todos los identificadores de código (clases, funciones, métodos, variables, parámetros, constantes,
módulos y paquetes) **DEBEN** escribirse en **inglés**, incluidos los términos del dominio tributario
(`AccessKey`, `voucher`, `issue_date`, `issuer_ruc`, `year`, `invoice`). Los identificadores **NO DEBEN**
contener tildes ni ñ. Se **DEBEN** seguir las convenciones de PEP 8: `snake_case` para funciones,
variables y módulos; `PascalCase` para clases; `UPPER_SNAKE_CASE` para constantes; y prefijo `_` para
miembros privados.

### Excepciones
- Nombres impuestos por bibliotecas o protocolos externos (p. ej. elementos y atributos XML del SRI como
  `claveAcceso` o `numeroComprobantes` cuando se usan como cadenas en XPath o en el sobre SOAP) se
  conservan tal cual; no aplican a identificadores de Python.
- Los laboratorios existentes (`LAB-001`, `LAB-002`, `LAB-003`) conservan su nomenclatura original; los
  laboratorios nuevos **DEBEN** cumplir este estándar.
- Código anterior a esta regla en `scripts/arch/` conserva sus nombres en español hasta su migración.

## Idioma de comentarios, mensajes y documentación
**ID:** idioma-espanol
**Estado:** Active

Todos los comentarios, docstrings, mensajes al usuario, mensajes de log y documentación del proyecto
**DEBEN** escribirse en español.

### Excepciones
Términos técnicos sin traducción habitual (p. ej. "backoff", "timeout", "XPath") y textos citados
literalmente de sistemas externos (mensajes del SRI, trazas de bibliotecas).

## Docstrings
**ID:** docstrings
**Estado:** Active

Los módulos, clases y funciones públicas de `src/` **DEBEN** tener docstring en estilo Google, con las
secciones `Args:`, `Returns:`, `Raises:` y `Example:` cuando apliquen. Se verifica con Ruff (reglas `D`,
`convention = "google"`).

### Excepciones
Las pruebas en `tests/` no requieren docstring en módulos, clases ni funciones (reglas `D100`–`D104`
ignoradas para `tests/**`). Los miembros privados (`_prefijo`) PUEDEN omitirlo.

## Resumen al inicio de cada archivo
**ID:** resumen-de-archivo
**Estado:** Active

Todo archivo Python de `src/`, `tests/` y `scripts/` **DEBE** comenzar con un docstring de módulo, en
español, claro y conciso (de 1 a 3 líneas), que indique qué contiene o qué hace el archivo. Los
docstrings de clases y funciones describen en español qué hace cada una, mientras sus nombres van en
inglés.

### Excepciones
Los laboratorios existentes no se modifican; los laboratorios nuevos **DEBEN** cumplir esta regla. Un
`__init__.py` vacío en `tests/` PUEDE omitirlo.

## Tipado estático
**ID:** tipado
**Estado:** Active

Todo el código de `src/` **DEBE** tener anotaciones de tipo completas y **DEBE** pasar mypy en modo
`strict` sin errores.

### Excepciones
Un `# type: ignore[<código>]` PUEDE usarse solo con el código de error explícito y un comentario en
español que justifique por qué (p. ej. tipos ausentes de una biblioteca externa).

## Linter y formato
**ID:** lint-formato
**Estado:** Active

El código **DEBE** pasar `ruff check` sin errores con las reglas `E`, `W`, `F`, `I`, `N`, `UP`, `B`,
`SIM` y `D` y un largo de línea de 100, y **DEBE** estar formateado con `ruff format` (sin diferencias en
`ruff format --check`).

### Excepciones
Los laboratorios ([`tests/laboratorios/`](../../tests/laboratorios/README.md)) están excluidos de Ruff y
mypy. Un `# noqa: <código>` PUEDE usarse con el código explícito y una justificación en español.

## Ganchos de pre-commit
**ID:** pre-commit
**Estado:** Active

Cada equipo de desarrollo **DEBE** tener instalado pre-commit (`.venv\Scripts\pre-commit install`), y la
configuración **DEBE** ejecutar `ruff check --fix`, `ruff format` y `mypy` antes de cada commit.

### Excepciones
Ninguna. Saltarse los ganchos (`--no-verify`) NO DEBE hacerse salvo emergencia documentada en el commit.

## Mensajes de commit
**ID:** mensajes-commit
**Estado:** Active

Los mensajes de commit **DEBEN** seguir Conventional Commits: el **tipo en inglés** (`feat`, `fix`,
`docs`, `test`, `refactor`, `chore`), un scope opcional y la **descripción en español en imperativo**.
Ejemplo: `feat(sri_web_service): descargar XML por clave de acceso`.

### Excepciones
Commits generados automáticamente por herramientas (p. ej. merges) PUEDEN conservar su formato propio.

## Criterios de cumplimiento

| ID | Requisito | Descripción | Automatizable | Enfoque | Verificación |
|----|-----------|-------------|---------------|---------|--------------|
| CR-001 | nomenclatura | Los nombres de clases, funciones, variables y constantes **DEBEN** cumplir PEP 8 (reglas `N` de Ruff sin errores) | yes | bloqueante | Pending |
| CR-002 | nomenclatura | Los identificadores de Python en `src/` y `tests/` **NO DEBEN** contener caracteres no ASCII (tildes, ñ) | yes | bloqueante | [checks/coding_style.py](../../scripts/arch/checks/coding_style.py) |
| CR-003 | nomenclatura | Todos los identificadores **DEBEN** estar en inglés, también los del dominio tributario (revisión de código) | no | warning | Pending |
| CR-004 | idioma-espanol | Comentarios, docstrings, mensajes al usuario, logs y documentación **DEBEN** estar en español (revisión de código) | no | warning | Pending |
| CR-005 | docstrings | Ruff **DEBE** tener activas las reglas `D` con `convention = "google"` y no reportar errores en `src/` | yes | bloqueante | Pending |
| CR-006 | tipado | mypy en modo `strict` **DEBE** terminar sin errores sobre el paquete `sri_descargas` | yes | bloqueante | Pending |
| CR-007 | lint-formato | `ruff check .` **DEBE** terminar sin errores con las reglas `E,W,F,I,N,UP,B,SIM,D` y `line-length = 100` configuradas | yes | bloqueante | Pending |
| CR-008 | lint-formato | `ruff format --check .` **DEBE** terminar sin archivos por reformatear | yes | bloqueante | Pending |
| CR-009 | pre-commit | `.pre-commit-config.yaml` **DEBE** declarar los ganchos `ruff check --fix`, `ruff format` y `mypy` | yes | bloqueante | Pending |
| CR-010 | mensajes-commit | Los mensajes de commit **DEBEN** cumplir Conventional Commits con tipo en inglés y descripción en español en imperativo | yes | warning | Pending |
| CR-011 | resumen-de-archivo | Todo archivo `.py` de `src/`, `tests/` y `scripts/` **DEBE** comenzar con un docstring de módulo en español | yes | bloqueante | [checks/coding_style.py](../../scripts/arch/checks/coding_style.py) |

## Referencias

- Decisión de origen **pendiente de documentar**: estas reglas se fijaron directamente como estándar, sin
  ADR propio (por eso `source_adrs` está vacío).
- [ADR-003: Stack Python 3.12 con pip, venv y pyproject.toml](../adr/ADR-003-stack-python-pip-venv.md) —
  entorno `.venv` donde se instalan Ruff, mypy y pre-commit.
- [Estándares de pruebas](testing.md)
- [PEP 8](https://peps.python.org/pep-0008/) · [Guía de estilo Google para docstrings](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)
- [Ruff](https://docs.astral.sh/ruff/) · [mypy](https://mypy.readthedocs.io/) · [pre-commit](https://pre-commit.com/)
- [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/)
