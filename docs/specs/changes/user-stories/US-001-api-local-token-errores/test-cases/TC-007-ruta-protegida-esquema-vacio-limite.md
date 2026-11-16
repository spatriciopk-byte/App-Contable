---
id: TC-007
type: test-case
status: Ready
test_type: [API Test]
created: 2026-11-16
perspective: Boundary
priority: Medium
criterion: AC-003
parent: US-001
created_by: "Patricio"
---
# TC-007 — Dado una ruta protegida, Cuando la cabecera usa otro esquema, no trae token o solo contiene `Bearer`, Entonces responde `401` con `TOKEN_MISSING`

## Precondiciones

- Existe al menos una ruta protegida registrada.
- Se actúa como la aplicación consumidora (o Postman) desde el mismo equipo.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Authorization | `Basic abc`, `abc`, `Bearer`, `Bearer ` (con espacio) y cadena vacía | Variantes en el límite del esquema Bearer |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar la petición con cada variante de `Authorization` | Todas responden `401` |
| 2 | Aplicación consumidora | Leer el cuerpo de cada respuesta | Todas traen `error.code` igual a `TOKEN_MISSING` |

## Resultado esperado final

Ninguna variante sin token Bearer utilizable pasa la autenticación.

## Observaciones

N/A
