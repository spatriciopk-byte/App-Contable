---
id: TC-062
type: test-case
status: Ready
test_type: [Unit, API Test]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-017
parent: US-002
created_by: "Patricio"
---
# TC-062 — Dado un trabajo con un modo de descarga, Cuando el ejecutor lo inicia, Entonces el puerto recibe ese mismo modo

## Precondiciones

- El servidor de desarrollo está activo con el ejecutor simulado y la aplicación consumidora tiene un token Bearer válido (US-001).
- El ejecutor simulado registra los argumentos que recibe.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| download_mode | `PENDING`, `FAILED_ONLY`, `ALL` | Uno por ejecución |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Aplicación consumidora | Enviar `POST /v1/downloads` con los datos de prueba con cada modo | Se completa el paso |
| 2 | Sistema | Leer lo que recibió el ejecutor | Recibe el modo exacto de la solicitud |

## Resultado esperado final

El modo llega sin cambios al puerto.

## Observaciones

La semántica de cada modo (qué claves se consultan, que `INVÁLIDA` nunca se consulta, sin duplicar comprobantes) la implementan las historias de descarga real; aquí solo se prueba la entrega del modo al puerto.
