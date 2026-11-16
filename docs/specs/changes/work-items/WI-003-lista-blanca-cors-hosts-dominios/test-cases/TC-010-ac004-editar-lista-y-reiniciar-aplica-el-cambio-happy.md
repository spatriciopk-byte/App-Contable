---
id: TC-010
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Happy Path
priority: Medium
criterion: AC-004
parent: WI-003
created_by: "Patricio"
---
# TC-010 — Dado un `allowlist.toml` editado, Cuando se reinicia el motor, Entonces el cambio rige sin tocar código

## Precondiciones

- Existe una carpeta temporal con un `config/allowlist.<ambiente>.toml` que se modifica en cada caso (entorno de desarrollo, equipo local).
- El servidor no está en ejecución.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| entrada nueva | `[cors] allowed_origins = ["http://localhost:3000"]` [propuesto] | Se agrega |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Operador | Cargar la lista con `allowed_origins = []` y consultar `Origin: http://localhost:3000` | Sin cabeceras CORS |
| 2 | Operador | Editar el archivo para agregar el origen y volver a cargar la lista (reinicio) | La carga termina bien |
| 3 | Operador | Repetir la consulta | La respuesta lleva `Access-Control-Allow-Origin: http://localhost:3000` |
| 4 | Operador | Quitar la entrada y recargar | Vuelve a no haber cabeceras CORS |

## Resultado esperado final

Agregar o quitar una entrada solo requiere editar el archivo y reiniciar.

## Observaciones

No hay recarga en caliente: el cambio se aplica al reiniciar.
