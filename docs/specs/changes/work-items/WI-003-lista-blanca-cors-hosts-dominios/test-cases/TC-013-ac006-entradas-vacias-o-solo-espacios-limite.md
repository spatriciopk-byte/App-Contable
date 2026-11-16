---
id: TC-013
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: High
criterion: AC-006
parent: WI-003
created_by: "Patricio"
---
# TC-013 — Dado una entrada vacía o solo con espacios en una lista, Cuando se carga, Entonces falla nombrando la sección y la clave

## Precondiciones

- Existe una carpeta temporal con un `config/allowlist.<ambiente>.toml` que se modifica en cada caso (entorno de desarrollo, equipo local).
- El servidor no está en ejecución.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `[inbound] allowed_hosts` | `["localhost", ""]` [propuesto] | Entrada vacía |
| `[outbound] allowed_domains` | `["   "]` [propuesto] | Solo espacios |
| `[cors] allowed_origins` | `[]` | Lista vacía (válida) |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar con `allowed_hosts = ["localhost", ""]` | Falla nombrando `[inbound] allowed_hosts` |
| 2 | Sistema | Cargar con `allowed_domains = ["   "]` | Falla nombrando `[outbound] allowed_domains` |
| 3 | Sistema | Cargar con `allowed_origins = []` | Se acepta (ningún origen permitido) |

## Resultado esperado final

Las entradas vacías se rechazan; una lista vacía de orígenes es válida.

## Observaciones

N/A
