# Revisión de código — WI-001-reorganizar-enums-por-carpeta-y-sufijo

**Veredicto:** ✅ Aprobado
**Fecha:** 2026-11-16
**Rama:** feature/WI-001-reorganizar-enums-por-carpeta-y-sufijo (base `main`, fde949c)
**Commit:** cd391b8
**Modo:** default
**Intención:** [WI-001](../specs/changes/work-items/WI-001-reorganizar-enums-por-carpeta-y-sufijo/README.md) (AC-001 a AC-006)

## Resumen

El cambio hace lo que pide el WI: mueve `ErrorCode` y `TokenValidationResult` a carpetas `enums/` con archivos `*_enum.py`, deja el puerto `token_validator.py` solo con el protocolo y agrega una validación de arquitectura que impide volver al desorden. No cambia comportamiento: el OpenAPI generado es idéntico al de `main`. No hay hallazgos bloqueantes, solo una observación menor.

## Evaluación por dimensión

| Dimensión | Estado | Comentario |
| --------- | ------ | ---------- |
| Intención | ✅ Evaluada | Cada criterio tiene su implementación; el movimiento conserva el historial (`R100`) y no deja reexportaciones. |
| Arquitectura y diseño | ✅ Evaluada | Cada enum vive en la capa que corresponde y el dominio sigue sin importar terceros (import-linter). |
| Feedback | ✅ Evaluada | Ver observación. |

Lo que está bien hecho:

- **Regla probada y separada del runner:** la lógica vive en `scripts/arch/lib/enum_rules.py`, como función pura con 11 pruebas, y el archivo de checks solo la invoca. Es el patrón correcto, porque los archivos de checks se ejecutan al importarse y no se podrían probar.
- **El puerto queda limpio:** `token_validator.py` define solo el contrato, así que un nuevo validador no arrastra el enum.
- **Código nuevo en inglés** y con docstring de módulo, también en las pruebas nuevas.

## Hallazgos

### 🟡 Menor — Fiabilidad: la regla solo detecta herencia directa de la biblioteca estándar

`_enum_class_names` mira las bases directas contra `Enum`, `StrEnum`, `IntEnum`, `Flag` e `IntFlag`. Una clase que herede de un enum base propio sin miembros (`class Base(Enum)` y luego `class Otro(Base)`) detectaría `Base` pero no `Otro`, y `ReprEnum` no está en la lista.
**Por qué importa poco:** hoy no existe ese patrón y el estándar lo pide para enum del código de producción, que es el caso común.
**Sugerencia:** si aparece herencia entre enum propios, resolver el nombre de la base contra las clases ya detectadas en el mismo archivo; y añadir `ReprEnum` a `ENUM_BASES`.

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=69517d5a564a913c92dc7bd012553a485e1ab64a · base=fde949c · generated=2026-11-16 -->
