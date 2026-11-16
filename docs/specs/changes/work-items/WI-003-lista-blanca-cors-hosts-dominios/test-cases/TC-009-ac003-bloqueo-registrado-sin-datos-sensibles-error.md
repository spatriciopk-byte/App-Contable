---
id: TC-009
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-003
parent: WI-003
created_by: "Patricio"
---
# TC-009 — Dado un bloqueo de URL, Cuando se registra en el log, Entonces no contiene credenciales ni parámetros de la URL

## Precondiciones

- El guardián de URLs salientes está creado con la lista `allowed_domains` indicada (entorno de desarrollo, equipo local).
- Las respuestas HTTP se simulan; no hay acceso a internet.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| URL bloqueada | Dominio `otro.example.com`, ruta `/ruta`, con usuario `usuario` y clave `clave` incrustados antes de la arroba y la consulta `?token=abc123` [propuesto] | Con credenciales y query; la URL se arma en el código de la prueba |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Validar la URL con el guardián | Se bloquea |
| 2 | Sistema | Leer el mensaje registrado | Nombra el dominio bloqueado (`otro.example.com`) |
| 3 | Sistema | Buscar `usuario`, `clave`, `token` y `abc123` en el log y en el mensaje del error | 0 coincidencias |

## Resultado esperado final

El registro del bloqueo identifica el dominio sin exponer datos sensibles.

## Observaciones

Aplica el estándar `api/sin-secretos-en-logs`.
