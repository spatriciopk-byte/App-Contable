---
id: TC-014
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-006
parent: WI-003
created_by: "Patricio"
---
# TC-014 — Dado el valor `*` en cualquiera de las tres listas, Cuando se carga, Entonces falla nombrando la sección y la clave

## Precondiciones

- Existe una carpeta temporal con un `config/allowlist.<ambiente>.toml` que se modifica en cada caso (entorno de desarrollo, equipo local).
- El servidor no está en ejecución.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| valor | `"*"` | En cada lista por separado |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar con `allowed_origins = ["*"]` | Falla nombrando `[cors] allowed_origins` |
| 2 | Sistema | Cargar con `allowed_hosts = ["*"]` | Falla nombrando `[inbound] allowed_hosts` |
| 3 | Sistema | Cargar con `allowed_domains = ["*"]` | Falla nombrando `[outbound] allowed_domains` |

## Resultado esperado final

Ninguna lista acepta el comodín.

## Observaciones

TC-031 de US-001 cubre solo `[cors]`.
