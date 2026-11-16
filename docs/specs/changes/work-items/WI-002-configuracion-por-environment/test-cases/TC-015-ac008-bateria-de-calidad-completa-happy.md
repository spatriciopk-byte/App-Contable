---
id: TC-015
type: test-case
status: Ready
test_type: [Manual]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-008
parent: WI-002
created_by: "Patricio"
---
# TC-015 — Dado el cambio implementado, Cuando se ejecuta la batería completa, Entonces todo pasa con cobertura mínima del 80 %

## Precondiciones

- Cambio implementado en la rama del WI.
- Entorno `.venv` preparado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| comandos | `pytest`, `ruff check .`, `mypy`, `lint-imports`, `scripts\arch\verify.py` | Desde la raíz |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Desarrollador | Ejecutar pytest con cobertura | Pasa; cobertura de ramas >= 80 % |
| 2 | Desarrollador | Ejecutar Ruff, mypy e import-linter | Sin errores |
| 3 | Desarrollador | Ejecutar `scripts\arch\verify.py` | Todos los criterios bloqueantes pasan |

## Resultado esperado final

La batería de calidad completa pasa.

## Observaciones

Manual por diseño: lo ejecuta `/quality-check` como compuerta de cierre.
