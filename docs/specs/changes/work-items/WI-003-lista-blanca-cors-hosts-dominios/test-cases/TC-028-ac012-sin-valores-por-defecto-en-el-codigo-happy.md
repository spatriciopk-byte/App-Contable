---
id: TC-028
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
# TC-028 — Dado el código de `src/`, Cuando se buscan el host, el puerto y la lista blanca por defecto, Entonces no aparecen

## Precondiciones

- Repositorio con el código de `src/sri_descargas/`.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| literales | los valores de host y puerto de `.env.dev` y la ruta `config/allowlist` | Salen de los archivos de ambiente |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Leer los valores de `SRI_DESCARGAS_HOST` y `SRI_DESCARGAS_PORT` de `.env.dev` y buscarlos en `src/` | 0 archivos |
| 2 | Sistema | Buscar `config/allowlist` en `src/` | 0 archivos |
| 3 | Sistema | Revisar que los campos de `AppSettings` no tienen valor por defecto | Todos son obligatorios |

## Resultado esperado final

Ningún valor de despliegue está escrito en el código.

## Observaciones

Prueba estática; reemplaza a TC-009 de WI-002.
