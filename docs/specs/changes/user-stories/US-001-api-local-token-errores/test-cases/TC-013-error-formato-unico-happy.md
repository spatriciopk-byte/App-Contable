---
id: TC-013
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-006
parent: US-001
created_by: "Patricio"
---
# TC-013 — Dado un error de la aplicación, Cuando se responde la petición, Entonces el cuerpo tiene la forma `{"error": {"code", "message"}}` con mensaje en español

## Precondiciones

- Existe una ruta que lanza un error del catálogo (por ejemplo, `JOB_NOT_FOUND` en pruebas).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| código | Cada uno de los 19 códigos del catálogo | Los HTTP responden con su estado; los de ejecución no tienen estado HTTP |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Provocar cada error HTTP del catálogo | Cada respuesta tiene solo la clave `error` |
| 2 | Aplicación consumidora | Leer `error.code` y `error.message` | El código pertenece al catálogo y el mensaje es un texto en español no vacío |

## Resultado esperado final

Todo error HTTP usa el formato único con un código del catálogo de la sección 8.1 del SRS-001.

## Observaciones

N/A
