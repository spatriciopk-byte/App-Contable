---
id: TC-004
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-27
perspective: Boundary
priority: Medium
criterion: AC-002
parent: US-015
created_by: "Patricio"
---
# TC-004 — Dado un listado con una clave repetida y una clave inválida, Cuando se lee, Entonces la repetida cuenta una vez y la inválida queda marcada sin consultarse

## Precondiciones

- Caso de uso `CreateDownloadFromListing` con dobles de registro y programador.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| file | Filas: 0510202601999999999900110010010000001011234567810 dos veces, 1810202601999999999900110010010000001021234567813 y la clave `12345` [propuesto] | Una clave de 5 dígitos es inválida |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|--------------------|
| 1 | Sistema | Lee el listado con la misma lectura del portal. | Detecta 2 claves válidas únicas y 1 inválida. |
| 2 | Sistema | Crea el trabajo. | `keys_to_query` trae las 2 válidas y `invalid_keys` la inválida. |

## Resultado esperado final

Cada clave válida se registra una sola vez y la inválida se resuelve como en el trabajo de descarga actual (estado INVÁLIDA, no se consulta).

## Observaciones

Misma regla que el listado del portal (BR-03).
