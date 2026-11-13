---
name: Estándares de pruebas
domain: testing
status: Active
last_update: 2026-11-13
source_adrs: [ADR-001, ADR-002, ADR-004]
tags: [testing, pytest, cobertura, respx, laboratorios, lopdp]
---

# Estándares de pruebas

Reglas de pruebas automatizadas, cobertura, datos de prueba y laboratorios (pruebas de concepto) del
repositorio. Aplica a las suites de [`tests/unit/`](../../tests/unit/), [`tests/integration/`](../../tests/integration/)
y a los experimentos de [`tests/laboratorios/`](../../tests/laboratorios/README.md). La configuración vive en
[`pyproject.toml`](../../pyproject.toml).

Comando de verificación (desde la raíz del repositorio):

```powershell
.venv\Scripts\pytest.exe
```

## Framework y pruebas unitarias
**ID:** pruebas-unitarias
**Estado:** Active

**pytest** es el framework de pruebas del proyecto. Las pruebas unitarias viven en `tests/unit/`, cubren
lógica pura (dominio y casos de uso con dobles de los puertos) y **NO DEBEN** acceder a la red ni al
disco, salvo a directorios temporales mediante el fixture `tmp_path`.

### Excepciones
Ninguna.

## Pruebas de integración
**ID:** pruebas-integracion
**Estado:** Active

Las pruebas de integración viven en `tests/integration/` y verifican los adaptadores de
`infrastructure`. **DEBEN** usar respuestas grabadas del SRI guardadas en
[`tests/integration/fixtures/`](../../tests/integration/fixtures/README.md) y simular el HTTP con
**respx**; **DEBEN** marcarse con `@pytest.mark.integration` y **NUNCA DEBEN** acceder a internet.

### Excepciones
El adaptador del portal (`infrastructure/sri_portal`, Playwright) no se prueba aquí: se valida en
laboratorios y manualmente (ver requisito `cobertura`).

## Cobertura
**ID:** cobertura
**Estado:** Active

La cobertura de ramas (`branch`) sobre `src/sri_descargas` **DEBE** ser de al menos **80 %**, configurada
en `pyproject.toml` con `--cov-fail-under=80`, de modo que pytest falle por debajo del umbral. El
adaptador `infrastructure/sri_portal` **DEBE** excluirse de la medición.

### Excepciones
`infrastructure/sri_portal` (depende del portal real) y la guarda `if __name__ == "__main__":`.

## Pruebas obligatorias
**ID:** pruebas-obligatorias
**Estado:** Active

Toda funcionalidad nueva en `src/` **DEBE** tener pruebas. Cada criterio de aceptación de una historia
**DEBE** tener al menos una prueba que lo verifique.

### Excepciones
Funcionalidad del adaptador `sri_portal`, que se valida en laboratorios o manualmente con evidencia
registrada.

## Nombres y estructura de las pruebas
**ID:** nombres-pruebas
**Estado:** Active

Los nombres de las pruebas **DEBEN** estar en español y describir el comportamiento con el patrón
`test_<que>_<condicion>_<resultado_esperado>` (p. ej. `test_clave_con_digito_invalido_lanza_error`). Cada
prueba **DEBERÍA** seguir la estructura preparar / ejecutar / verificar, marcada con comentarios en
español (`# Preparar`, `# Ejecutar`, `# Verificar`).

### Excepciones
Pruebas triviales de una sola línea PUEDEN omitir los comentarios de estructura.

## Datos de prueba
**ID:** datos-prueba
**Estado:** Active

Los fixtures construidos a partir de datos reales (XML, reportes `.txt`, respuestas del SRI) **DEBEN**
estar anonimizados (RUC, razón social, claves de acceso, montos identificables), conforme a la LOPDP.

### Excepciones
Ninguna.

## Laboratorios
**ID:** laboratorios
**Estado:** Active

Un laboratorio es un experimento corto para responder una pregunta técnica antes de escribir código de
producción. Cada laboratorio **DEBE** vivir en `tests/laboratorios/LAB-XXX-slug/` con un `README.md`
basado en la [plantilla](../../tests/laboratorios/_plantilla/README.md) (pregunta, hipótesis, cómo
ejecutar, resultado, conclusión y estado: `En curso`, `Viable → pasa a código`, `Viable con ajustes` o
`Descartado`), y **DEBE** registrarse en el [índice de laboratorios](../../tests/laboratorios/README.md).
pytest, Ruff, mypy y la cobertura **DEBEN** excluirlos. El código de `src/` **NUNCA DEBE** importar de un
laboratorio: el aprendizaje se reescribe en `src/` con pruebas. Su carpeta `salida/` **DEBE** estar
ignorada por git, y **NUNCA DEBEN** versionarse credenciales ni datos reales. Los laboratorios descartados
**NO DEBEN** borrarse.

### Excepciones
Ninguna.

## Criterios de cumplimiento

| ID | Requisito | Descripción | Automatizable | Enfoque | Verificación |
|----|-----------|-------------|---------------|---------|--------------|
| CR-001 | pruebas-unitarias | pytest **DEBE** estar configurado con `testpaths` = `tests/unit` y `tests/integration`, y la suite **DEBE** pasar sin fallos | yes | bloqueante | Pending |
| CR-002 | pruebas-unitarias | Las pruebas de `tests/unit/` **NO DEBEN** acceder a la red ni al disco fuera de `tmp_path` | no | bloqueante | Pending |
| CR-003 | pruebas-integracion | Las pruebas de `tests/integration/` **DEBEN** usar respuestas grabadas y respx, llevar `@pytest.mark.integration` y no acceder a internet | yes | bloqueante | Pending |
| CR-004 | cobertura | La cobertura de ramas sobre `sri_descargas` **DEBE** ser ≥ 80 % (`branch = true` y `--cov-fail-under=80` configurados) | yes | bloqueante | Pending |
| CR-005 | cobertura | `infrastructure/sri_portal` **DEBE** estar excluido de la cobertura (`omit` en `[tool.coverage.run]`) | yes | bloqueante | Pending |
| CR-006 | pruebas-obligatorias | Toda funcionalidad nueva en `src/` **DEBE** tener pruebas (revisión de código) | no | bloqueante | Pending |
| CR-007 | pruebas-obligatorias | Cada criterio de aceptación de una historia **DEBE** tener al menos una prueba (matriz de trazabilidad) | no | bloqueante | Pending |
| CR-008 | nombres-pruebas | Los nombres de las pruebas **DEBEN** estar en español y seguir `test_<que>_<condicion>_<resultado_esperado>` | no | warning | Pending |
| CR-009 | datos-prueba | Los fixtures con datos reales **DEBEN** estar anonimizados (LOPDP) | no | bloqueante | Pending |
| CR-010 | laboratorios | Cada carpeta `LAB-XXX-slug/` **DEBE** tener `README.md` con estado válido y figurar en el índice de laboratorios | yes | warning | Pending |
| CR-011 | laboratorios | pytest (`norecursedirs`), Ruff (`extend-exclude`), mypy y cobertura **DEBEN** excluir `tests/laboratorios` | yes | bloqueante | Pending |
| CR-012 | laboratorios | Ningún módulo de `src/` **DEBE** importar de `tests/laboratorios` | yes | bloqueante | Pending |
| CR-013 | laboratorios | `.gitignore` **DEBE** ignorar `tests/laboratorios/**/salida/` y **NO DEBEN** versionarse credenciales ni datos reales | yes | bloqueante | Pending |

## Referencias

- [ADR-001: Estrategia de obtención de comprobantes del SRI](../adr/ADR-001-estrategia-obtencion-comprobantes-sri.md) — origen de `CR-005`.
- [ADR-002: Arquitectura hexagonal (puertos y adaptadores)](../adr/ADR-002-arquitectura-hexagonal.md) — origen de `CR-002`.
- [ADR-004: Cliente SOAP propio del web service de autorización](../adr/ADR-004-cliente-soap-propio-httpx-lxml.md) — origen de `CR-003`.
- El resto de criterios se fijaron directamente como estándar; su decisión de origen está **pendiente de
  documentar**.
- [Estándares de estilo de código](coding-style.md)
- [Índice de laboratorios](../../tests/laboratorios/README.md) · [Plantilla de laboratorio](../../tests/laboratorios/_plantilla/README.md)
- [pytest](https://docs.pytest.org/) · [pytest-cov](https://pytest-cov.readthedocs.io/) · [respx](https://lundberg.github.io/respx/)
