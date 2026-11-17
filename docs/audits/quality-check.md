# Verificaciones automatizadas — US-006-listado-claves-por-tipo

**Veredicto:** ✅ Aprobado
**Fecha:** 2026-11-17 20:10
**Rama:** feature/US-006-listado-claves-por-tipo
**Commit:** 8e5c6d4
**Modo:** default
**Estándar de testing:** docs/standards/testing.md (requisitos vigentes: pruebas-unitarias, pruebas-integracion, cobertura)

## Resumen

Se ejecutaron tipado, linter, validaciones de arquitectura, pruebas unitarias, cobertura y pruebas de integración sobre todo el repositorio. Todo pasó: 827 pruebas en verde y 99,56 % de cobertura (umbral 80 %). La validación de arquitectura mantiene el aviso no bloqueante `security/CR-006`.

## Verificaciones

Leyenda de estados: ✅ Pasó · ❌ Falló · ⏭️ Omitido · ⏸️ Pendiente · — No aplica · ℹ️ Informativo.

| # | Check | Comando | Categoría | Estado | Detalle | Duración |
| - | ----- | ------- | --------- | ------ | ------- | -------- |
| 1 | tipado | `.venv\Scripts\mypy.exe` | Bloqueante | ✅ Pasó | 97 archivos, 0 errores | — |
| 2 | linter | `.venv\Scripts\ruff.exe check .` | Bloqueante | ✅ Pasó | 0 errores, 0 warnings | — |
| 3 | arquitectura | `.venv\Scripts\python.exe scripts\arch\verify.py` | Bloqueante | ✅ Pasó | 17 criterios pasan, 1 aviso (CR-006), 0 violaciones | — |
| 4 | unit tests | `.venv\Scripts\pytest.exe tests/unit --no-cov` | Bloqueante | ✅ Pasó | 670 passed | 2,3 s |
| 5 | coverage | `.venv\Scripts\pytest.exe` | Bloqueante | ✅ Pasó | 99,56 % (umbral 80 %) | 11,4 s |
| 6 | integración | `.venv\Scripts\pytest.exe tests/integration --no-cov` | Bloqueante | ✅ Pasó | 157 passed | 6,1 s |

### Detalle de checks fallidos

Sin checks fallidos.

## Próximas acciones

1. Decidir con `arch-manage` si `security/CR-006` exceptúa `portal_selectors.py`.

<!-- quality-check:verdict=APPROVED · fingerprint=7210e7ab74401be9bab5f161da1f9a566054825d · generated=2026-11-17 -->
