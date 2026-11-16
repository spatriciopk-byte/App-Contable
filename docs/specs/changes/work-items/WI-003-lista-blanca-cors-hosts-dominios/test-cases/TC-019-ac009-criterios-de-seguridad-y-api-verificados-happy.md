---
id: TC-019
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-009
parent: WI-003
created_by: "Patricio"
---
# TC-019 — Dado el estándar de seguridad y el de API, Cuando se revisan sus criterios nuevos, Entonces tienen verificación enlazada y el runner pasa

## Precondiciones

- Repositorio clonado.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| criterios | `security/CR-005`, `security/CR-006`, `api/CR-008`, `api/CR-009` | Hoy con verificación `Pending` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Leer la columna Verificación de esos cuatro criterios | Ninguno queda en `Pending`: cada uno enlaza su check o su prueba |
| 2 | Sistema | Ejecutar `scripts\arch\verify.py` | Los criterios `security` aparecen como PASS |
| 3 | Sistema | Comprobar que ADR-011 figura en `source_adrs` de ambos estándares | Figura |

## Resultado esperado final

Las reglas de la lista blanca son verificables y están verificadas.

## Observaciones

N/A
