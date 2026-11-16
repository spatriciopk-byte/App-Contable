---
type: progress
work: WI-001-reorganizar-enums-por-carpeta-y-sufijo
status: In Progress
kind: maintenance
created: "2026-11-16 15:27"
updated: "2026-11-16 15:29"
---
# Progreso

## WI-001-reorganizar-enums-por-carpeta-y-sufijo: Reorganizar los enum en carpetas enums/ con archivos *_enum.py

## Unidades

### WI-001: Reorganizar los enum en carpetas enums/ con archivos *_enum.py

<!-- unit:id=WI-001 · status=Done -->
**Estado:** Done
**Iniciado:** 2026-11-16 15:27
**Finalizado:** 2026-11-16 15:29
**Implementador:** Patricio / Claude / claude-sonnet-5-5

**Archivos:**
```
~ docs/standards/architecture.md
~ pyproject.toml
~ scripts/arch/checks/architecture.py
+ scripts/arch/lib/enum_rules.py
+ src/sri_descargas/application/enums/__init__.py
+ src/sri_descargas/application/enums/token_validation_result_enum.py
~ src/sri_descargas/application/ports/token_validator.py
+ src/sri_descargas/domain/enums/__init__.py
+ src/sri_descargas/domain/enums/error_code_enum.py
- src/sri_descargas/domain/error_codes.py
~ src/sri_descargas/infrastructure/auth/any_token_validator.py
~ src/sri_descargas/interfaces/api/auth.py
~ src/sri_descargas/interfaces/api/errors.py
~ tests/integration/api/api_inspection.py
~ tests/integration/api/test_autenticacion_bearer.py
~ tests/integration/api/test_cr002_formato_error_unico.py
~ tests/integration/api/test_cr005_errores_en_manual.py
~ tests/unit/test_any_token_validator.py
~ tests/unit/test_api_errors.py
+ tests/unit/test_enum_rules.py
~ tests/unit/test_token_validator.py
```

**Notas:**
- Sin test cases definidos (decisión del usuario: continuar sin ellos); las pruebas salen de AC-001 a AC-006.
- Verificación: 155 pruebas pasan (144 previas + 11 nuevas) con 100 % de cobertura; Ruff, mypy, import-linter y `verify.py` (14 PASS) limpios. El OpenAPI de la API es idéntico antes y después.
- `architecture/CR-007` quedó verificado en `scripts/arch/checks/architecture.py`; se comprobó con una mutación temporal (enum fuera de `enums/`) que el chequeo falla y vuelve a pasar al retirarla.

**Decisiones adicionales:**
- Se añadió `scripts/arch/lib` al `pythonpath` de pytest para poder probar la regla `enum_rules` desde `tests/unit/`.
- La regla vive en `scripts/arch/lib/enum_rules.py` (lógica pura y probada) y el archivo de checks solo la invoca, porque los archivos de checks se ejecutan al importarse y no son importables desde pruebas.
- Se actualizó la columna Verificación de `CR-007` en `docs/standards/architecture.md` (de `Pending` al enlace del chequeo), tal como indica el flujo de `arch-manage`.
- El código nuevo usa identificadores en inglés, incluidas las pruebas nuevas.
