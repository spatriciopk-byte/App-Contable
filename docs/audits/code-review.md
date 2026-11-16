# Revisión de código — WI-004-ambiente-desde-archivo-env

**Veredicto:** ✅ Aprobado
**Fecha:** 2026-11-16 18:35
**Rama:** feature/WI-004-ambiente-desde-archivo-env (base: main @ 5b88302)
**Commit:** d3ea92f + cambios sin commitear
**Modo:** default
**Intención:** [WI-004](../specs/changes/work-items/WI-004-ambiente-desde-archivo-env/README.md) — elegir el ambiente desde un archivo de configuración, sin valor por defecto en el código.

## Resumen

El cambio cumple lo pedido: `SRI_DESCARGAS_ENV` se lee del entorno del proceso o de `ambiente.env`, el código ya no define ambiente por defecto y la ausencia o un valor inválido terminan el arranque con un mensaje claro en español. Reutiliza `pydantic-settings` (sin dependencias nuevas) y mantiene la precedencia existente. Sin hallazgos bloqueantes.

## Dimensiones

| Dimensión | Estado |
| --------- | ------ |
| Intención | ✅ Evaluada: AC-001 a AC-006 de WI-004 implementados en [app_settings.py](../../src/sri_descargas/infrastructure/config/app_settings.py) |
| Arquitectura y diseño | ✅ Evaluada: el cambio queda en `infrastructure/config`; `domain` y `application` no se tocan |
| Feedback | ✅ Evaluada |

## Hallazgos

### 🟡 Menor — Mantenibilidad: `ambiente.env` se busca en la carpeta de ejecución

[app_settings.py:108](../../src/sri_descargas/infrastructure/config/app_settings.py#L108) usa una ruta relativa, igual que ya hacen `.env` y `.env.<ambiente>`; es coherente con WI-002/WI-003. **Por qué importa:** ejecutar el motor desde otra carpeta produce "Falta la variable SRI_DESCARGAS_ENV" aunque el archivo exista. **Sugerencia:** si el ejecutable se distribuye, resolver las rutas respecto a la raíz de instalación en una tarea aparte; no bloquea.

### 💡 Sugerencia — Compatibilidad: valor antiguo en `.env`

Un `SRI_DESCARGAS_ENV` que alguien tuviera en su `.env` local ya no se lee y se ignora sin aviso. Es un cambio deliberado; basta con mencionarlo al comunicar el cambio.

## Aspectos positivos

- Se eliminó `DEFAULT_ENVIRONMENT` y el mensaje de error nombra la variable, el archivo y los valores válidos.
- Las pruebas cubren precedencia entorno > archivo, ausencia, valor vacío y valor inválido.
- Se añadió una prueba parametrizada que verifica que la documentación y los encabezados mencionan `ambiente.env` y no presentan `dev` como ambiente por defecto (AC-006).
- La docstring del módulo, la guía, el manual y el estándar `devops.md` quedaron alineados con el comportamiento.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=6217513d4a55e8654ec16272c316ca7956571e6d · base=5b88302 · generated=2026-11-16 -->
