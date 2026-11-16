---
id: TC-023
type: test-case
status: Ready
test_type: [Unit]
created: 2026-11-16
perspective: Boundary
priority: High
criterion: AC-011
parent: WI-003
created_by: "Patricio"
---
# TC-023 — Dado un host no local que el operador agregó a `allowed_hosts`, Cuando se arranca el motor, Entonces se permite por decisión explícita

## Precondiciones

- Existe una carpeta temporal con un `config/allowlist.<ambiente>.toml` que se modifica en cada caso (entorno de desarrollo, equipo local).
- El servidor no está en ejecución.

## Datos de prueba

| Campo | Valor | Notas |
|-------|-------|-------|
| `SRI_DESCARGAS_HOST` | `192.168.1.20` [propuesto] | No local |
| `allowed_hosts` | `["127.0.0.1", "localhost", "192.168.1.20"]` [propuesto] | Agregado a mano |

## Pasos de ejecución

| # | Actor | Acción | Resultado esperado |
|---|-------|--------|-----------------------------|
| 1 | Sistema | Cargar la configuración y la lista con esos valores | La validación del host de escucha pasa |
| 2 | Sistema | Quitar `192.168.1.20` de la lista y repetir | Termina con código 1 nombrando la variable y la lista |

## Resultado esperado final

Exponer la API a la red solo es posible editando la lista, de forma deliberada y visible en el repositorio.

## Observaciones

Si se decide prohibir hosts no locales aunque figuren en la lista, este caso queda `Obsolete`.
