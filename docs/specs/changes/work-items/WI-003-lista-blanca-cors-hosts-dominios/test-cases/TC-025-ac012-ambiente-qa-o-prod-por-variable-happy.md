---
id: TC-025
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Happy Path
priority: High
criterion: AC-012
parent: WI-003
created_by: "Patricio"
---
# TC-025 — Dado `SRI_DESCARGAS_ENV` con `qa` o `prod`, Cuando se carga la configuración, Entonces se usa el archivo de ese ambiente

## Precondiciones

- Carpeta temporal con los archivos `.env.<ambiente>` del caso y la lista blanca que apuntan (entorno de desarrollo, equipo local).
- No hay variables `SRI_DESCARGAS_*` definidas en el proceso.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `.env.qa` | puerto `8801` [propuesto] | |
| `.env.prod` | puerto `8802` [propuesto] | |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar con `SRI_DESCARGAS_ENV=qa` | Puerto `8801` |
| 2 | Sistema | Cargar con `SRI_DESCARGAS_ENV=prod` | Puerto `8802` |

## Resultado esperado final

Cada ambiente carga su propio archivo.

## Observaciones

N/A
