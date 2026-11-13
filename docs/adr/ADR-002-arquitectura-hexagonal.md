---
id: ADR-002
status: Accepted
last_update: 2026-11-13
deciders: [Patricio (dueño del producto)]
tags: [arquitectura, hexagonal, puertos-y-adaptadores, python, src-layout]
supersedes: null
superseded_by: null
emits: [testing/CR-002, architecture/CR-001, architecture/CR-002]
---

# ADR-002: Arquitectura hexagonal (puertos y adaptadores)

## Contexto

El motor depende de dos sistemas externos que el proyecto no controla y que pueden cambiar sin aviso:
el portal SRI en Línea (automatizado con Playwright) y el web service SOAP de autorización (ver
[ADR-001](ADR-001-estrategia-obtencion-comprobantes-sri.md)). Además, la misma lógica deberá servir hoy a
una interfaz de línea de comandos y mañana a una app de escritorio con licencias.

Drivers:

- **Aislar el cambio**: un cambio del SRI no debe propagarse a las reglas de negocio (validación de la
  clave de acceso, conciliación, idempotencia).
- **Testeabilidad**: el dominio y los casos de uso deben probarse sin red, sin navegador y sin disco.
- **Reutilización**: la futura app de escritorio debe consumir los mismos casos de uso que la CLI.

## Decisión

Se adopta una **arquitectura hexagonal (puertos y adaptadores)** en el paquete `sri_descargas`, con
diseño `src/` ([`src/sri_descargas/`](../../src/sri_descargas/__init__.py)):

- **`domain`** — entidades y reglas puras (clave de acceso, comprobante). Sin dependencias externas ni de
  otras capas.
- **`application`** — `ports` (protocolos `typing.Protocol`) y `use_cases` (orquestación). Depende solo
  de `domain`.
- **`infrastructure`** — adaptadores que implementan los puertos: `sri_portal` (Playwright),
  `sri_web_service` (httpx) y `persistence` (SQLite/archivos).
- **`interfaces`** — puntos de entrada: `cli` hoy, app de escritorio después. Arman (inyectan) las
  dependencias concretas.

Regla de dependencias: **apuntan hacia adentro** — `interfaces`/`infrastructure` → `application` →
`domain`.

## Alternativas consideradas

- **Capas simples (modelos / servicios / utilidades)**: menos ceremonia, pero mezcla la lógica de negocio
  con el acceso al SRI y dificulta probar sin red o cambiar un canal. Descartada.
- **Módulos por funcionalidad**: agrupa por caso de uso, pero no fija una dirección de dependencias ni
  separa los adaptadores frágiles del SRI. Descartada.

## Consecuencias

### Positivas

- Si el SRI cambia, solo cambia el adaptador afectado.
- El dominio y los casos de uso se prueban con dobles de los puertos, sin red
  ([testing/CR-002](../standards/testing.md#criterios-de-cumplimiento)).
- La futura app de escritorio reutiliza `application` y `domain` sin cambios; solo añade una interfaz.

### Negativas / trade-offs

- Más archivos e indirección (protocolos, composición en `interfaces`) que una solución de capas simples.
- La regla de dependencias requiere disciplina; mientras no exista una verificación automática, se cuida
  en revisión de código.

## Referencias

- [ADR-001: Estrategia de obtención de comprobantes del SRI](ADR-001-estrategia-obtencion-comprobantes-sri.md)
- [Estándares de pruebas](../standards/testing.md) — criterio emitido `testing/CR-002`
- [Arquitectura de la solución](../propuestas/arquitectura-solucion.md)
- [Hexagonal Architecture — Alistair Cockburn](https://alistair.cockburn.us/hexagonal-architecture/)
- [PEP 544 — Protocols](https://peps.python.org/pep-0544/)
