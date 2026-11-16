---
id: TC-002
type: test-case
status: Ready
test_type: [Manual]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-001
parent: US-001
created_by: "Patricio"
---
# TC-002 — Dado el servidor en ejecución, Cuando se intenta conectar al puerto desde otra dirección del equipo o de la red, Entonces la conexión es rechazada

## Precondiciones

- El servidor está en ejecución en `127.0.0.1:8765` con la configuración por defecto, sin variables `SRI_DESCARGAS_*` (entorno de desarrollo, equipo local).
- El equipo tiene otra dirección IP (por ejemplo, la de la red local) o hay un segundo equipo en la misma red.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| dirección externa | IP local del equipo, p. ej. `192.168.1.20` [propuesto] | Distinta de `127.0.0.1` |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `GET http://<IP-local>:8765/health` desde el mismo equipo o desde otro equipo de la red | La conexión es rechazada (no hay respuesta HTTP) |
| 2 | Aplicación consumidora | Enviar `GET http://127.0.0.1:8765/health` | Responde `200` |

## Resultado esperado final

Con la configuración por defecto solo las conexiones a `127.0.0.1` son atendidas; cualquier otra dirección es rechazada.

## Observaciones

Manual por diseño: requiere una dirección de red distinta de la local (otro equipo o IP del adaptador) que la suite automática no controla. La parte automatizable (host por defecto) la cubre TC-001; el rechazo por cabecera `Host` lo cubre TC-025.
