---
id: TC-027
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Error
priority: High
criterion: AC-012
parent: WI-003
created_by: "Patricio"
---
# TC-027 — Dado un archivo de ambiente sin host, puerto o lista blanca, Cuando se arranca el motor, Entonces termina con código 1 nombrando la variable

## Precondiciones

- Carpeta temporal con los archivos `.env.<ambiente>` del caso y la lista blanca que apuntan (entorno de desarrollo, equipo local).
- No hay variables `SRI_DESCARGAS_*` definidas en el proceso.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `.env.dev` | sin `SRI_DESCARGAS_HOST` [propuesto] | Falta una variable |
| `.env.dev` | sin `SRI_DESCARGAS_PORT` [propuesto] | |
| `.env.dev` | sin `SRI_DESCARGAS_ALLOWLIST_FILE` [propuesto] | |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Arrancar con cada archivo incompleto | Termina con código 1 |
| 2 | Sistema | Leer el mensaje | Está en español y nombra la variable que falta y el archivo donde definirla |
| 3 | Sistema | Comprobar que no se invocó `run_server` | El servidor no inicia |

## Resultado esperado final

Sin valores por defecto en el código, faltar una variable impide el arranque.

## Observaciones

N/A
