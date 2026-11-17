# Reporte de cobertura — US-004-bitacora-mensual-bot

**Veredicto:** ⚠️ Aprobado con observaciones
**Fecha:** 2026-11-17 14:00
**Rama:** feature/US-004-bitacora-mensual-bot
**Commit:** 4766e85
**Trabajo:** [US-004](./README.md)

## Resumen

Cuatro de los cinco criterios están cubiertos por pruebas automatizadas que pasan; AC-002 (sin `print()` en `src/`) se garantiza con una regla estática y no con una prueba, por lo que queda parcial. Ningún criterio está sin cubrir.

**Pruebas:** caché fresca de `quality-check` (commit 4766e85, 2026-11-17). unit `PASS` · pruebas-integracion `PASS`.

**Cobertura de criterios de aceptación**

| Total | ✅ Cubierto | ⚠️ Parcial | ❌ Sin cubrir |
| ----- | --------- | --------- | ------------ |
| 5     | 4         | 1         | 0            |

## Cobertura por criterio

| Criterio | Descripción | Estado | Observaciones |
| -------- | ----------- | ------ | ------------- |
| AC-001 | Bitácora conforme al estándar de observabilidad (evento ISO 8601, id, paso, estado; archivos mensuales `.log`/`.jsonl`; retención de 12 meses) | ✅ Cubierto | La US no tiene test cases; el mapeo se infirió de las pruebas del repo. |
| AC-002 | `src/` no usa `print()` fuera de la capa de interfaces | ⚠️ Parcial | Se verifica con la regla Ruff `T201` y `observability/CR-007` de `verify.py` (ambos en verde), no con una prueba automatizada propia. Mapeo inferido. |
| AC-003 | Sin clave ni token en la bitácora; RUC parcialmente oculto | ✅ Cubierto | Mapeo inferido. |
| AC-004 | Captura solo en `ERROR` y evento de fin siempre (también ante cancelación o parada) | ✅ Cubierto | Mapeo inferido. |
| AC-005 | Registro mediante un puerto inyectable | ✅ Cubierto | Mapeo inferido; la inyección se prueba con una bitácora de prueba en `RunDownloadJob`. |

## Matriz de trazabilidad

| Criterio | TC | Tipo | Evidencia | Ejecución | Resultado |
| -------- | -- | ---- | --------- | --------- | --------- |
| AC-001 | — | Unit | `tests/unit/test_audit_event.py` | quality-check | ✅ Pasó |
| AC-001 | — | Unit | `tests/unit/test_monthly_audit_log.py` | quality-check | ✅ Pasó |
| AC-002 | — | — | — | — | ❌ Sin evidencia |
| AC-003 | — | Unit | `tests/unit/test_audit_event.py` | quality-check | ✅ Pasó |
| AC-003 | — | Unit | `tests/unit/test_monthly_audit_log.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_audit_screenshots.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_run_download_job_audit.py` | quality-check | ✅ Pasó |
| AC-004 | — | Unit | `tests/unit/test_parada_servidor.py` | quality-check | ✅ Pasó |
| AC-005 | — | Unit | `tests/unit/test_run_download_job_audit.py` | quality-check | ✅ Pasó |

## Observaciones y pendientes

- AC-002: si se quiere cubrirlo con una prueba, añadir una que recorra `src/` buscando `print(` fuera de `interfaces/cli/` y `__main__.py`; hoy lo garantizan `ruff` (T201) y `scripts/arch/verify.py` (CR-007).

<!-- coverage-verify:verdict=APPROVED_WITH_NOTES · fingerprint=202ece9657067eec962cd09fcf002495070dfe74 · spec=2eb2a705a6b1bcf3bb4ae1b55e487d089ad088c1 · generated=2026-11-17 -->
