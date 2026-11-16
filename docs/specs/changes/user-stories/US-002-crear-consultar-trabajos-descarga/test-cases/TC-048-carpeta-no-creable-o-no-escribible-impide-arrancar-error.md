---
id: TC-048
type: test-case
status: Ready
test_type: [Integration]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-013
parent: US-002
created_by: "Patricio"
---
# TC-048 — Dado una carpeta que no se puede crear o escribir, Cuando arranca el servidor, Entonces termina con código 1 y un mensaje en español que nombra la carpeta

## Precondiciones

- Carpeta de destino de solo lectura o ruta inválida.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| Destino | Ruta inválida o sin permiso de escritura [propuesto] |  |
| Logs | Idem, en otra ejecución |  |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar con el destino inválido | Termina con código 1 y el mensaje nombra la variable y la carpeta |
| 2 | Sistema | Arrancar con la carpeta de logs inválida | Igual |

## Resultado esperado final

El servidor no queda escuchando.

## Observaciones

La clave del SRI no interviene en el arranque.
