---
id: TC-020
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-010
parent: US-001
created_by: "Patricio"
---
# TC-020 — Dado un puerto ocupado por otro programa, Cuando se intenta arrancar el servidor, Entonces termina con un mensaje en español y código de salida 1

## Precondiciones

- Otro proceso escucha en el puerto elegido (en pruebas, un socket abierto por la propia prueba).

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| puerto ocupado | Uno libre tomado dinámicamente [propuesto] | Evita colisiones con otros programas |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar el servidor en el puerto ocupado | No arranca `uvicorn` |
| 2 | Sistema | Leer el mensaje y el código de salida | Mensaje en español que indica que el puerto ya está en uso; código de salida `1` |

## Resultado esperado final

El servidor no se inicia y avisa en español.

## Observaciones

N/A
