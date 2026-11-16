# Verificaciones automatizadas — US-001-api-local-token-errores

**Veredicto:** ✅ Aprobado
**Fecha:** 2026-11-16
**Rama:** feature/US-001-api-local-token-errores
**Commit:** b6eb510
**Modo:** default

## Resumen

Se ejecutó la batería completa sobre la rama, ya con `main` integrada. La caché de pruebas seguía fresca (mismo fingerprint, porque lo traído de `main` fue solo documentación y `.gitignore`), así que se reutilizaron los resultados de las pruebas y se ejecutaron de nuevo los checks estáticos. No hay fallos ni checks omitidos.

## Verificaciones

Leyenda de estados: `✅` Pasó · `❌` Falló · `⏭️` Omitido · `⏸️` Pendiente · `—` No aplica · `ℹ️` Informativo.

| # | Check | Comando | Categoría | Estado | Detalle | Duración |
| - | ----- | ------- | --------- | ------ | ------- | -------- |
| 1 | tipado | `.venv\Scripts\mypy.exe` | Bloqueante | ✅ Pasó | 0 errores en 24 archivos | — |
| 2 | linter | `.venv\Scripts\ruff.exe check .` y `format --check .` | Bloqueante | ✅ Pasó | 0 errores; 144 archivos con formato correcto | — |
| 3 | arquitectura | `.venv\Scripts\python.exe scripts\arch\verify.py` | Bloqueante | ✅ Pasó | 13 criterios, 0 violaciones (de caché) | — |
| 4 | pruebas unitarias | `.venv\Scripts\pytest.exe tests/unit --no-cov` | Bloqueante | ✅ Pasó | 87 pasaron, 0 fallaron (de caché) | — |
| 5 | cobertura | `.venv\Scripts\pytest.exe` | Bloqueante | ✅ Pasó | 100 % líneas y ramas (umbral 80 %); 144 pasaron (de caché) | — |
| 6 | pruebas de integración | `.venv\Scripts\pytest.exe tests/integration -m integration --no-cov` | Bloqueante | ✅ Pasó | 57 pasaron (de caché) | — |

El contrato de capas (`lint-imports`) también pasó: 1 contrato cumplido, 0 rotos.

### Detalle de checks fallidos

Sin checks fallidos.

## Próximas acciones

Sin acciones pendientes.

<!-- quality-check:verdict=APPROVED · fingerprint=618f481bd635c07448b055875e6fa1e31bf12ee8 · generated=2026-11-16 -->
