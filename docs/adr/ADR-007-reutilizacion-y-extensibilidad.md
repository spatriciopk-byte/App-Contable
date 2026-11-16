---
id: ADR-007
status: Accepted
last_update: 2026-11-16
deciders: [Patricio (dueño del producto)]
tags: [reutilizacion, dry, extensibilidad, solid, abierto-cerrado, mantenibilidad]
supersedes: null
superseded_by: null
emits: [architecture/CR-003, architecture/CR-004, architecture/CR-005, architecture/CR-006]
---

# ADR-007: Reutilización de código y diseño abierto a la extensión

## Contexto

El motor crecerá por fases: más tipos de comprobante, una API con validación real de token, nuevas
salidas (Excel, PDF) y, a futuro, una aplicación de escritorio que lo consuma. Código duplicado y
estructuras cerradas (cadenas de `if/elif` por tipo, clases que hay que modificar para cada novedad)
encarecen cada cambio, multiplican los defectos y dificultan que varias personas o agentes trabajen sin
pisarse. El proyecto lo desarrollan personas y agentes de IA, que tienden a crear código nuevo sin
buscar antes si ya existe algo equivalente.

## Decisión

Se adoptan dos principios para todo el código de producción de `src/`:

- **Reutilizar antes de crear:** antes de escribir una función, clase o utilidad, se busca en el
  repositorio si ya existe una equivalente y se reutiliza o se generaliza; no se copia ni se reescribe.
  Un bloque de código repetido se extrae a una función o clase común.
- **Abierto a la extensión, cerrado a la modificación:** los puntos donde el sistema variará (tipos de
  comprobante, validadores de token, adaptadores del portal y del web service, formatos de salida) se
  modelan con puertos (protocolos o clases base), inyección de dependencias o registros, de modo que
  agregar un caso nuevo sea añadir código y no editar lo existente. Se evitan las cadenas de `if/elif`
  por tipo y las funciones con muchas ramas.

La verificación combina herramientas gratuitas (pylint para duplicados y Ruff para complejidad) con
revisión de código para lo que no se puede automatizar.

## Alternativas consideradas

- **Solo revisión de código:** no escala con agentes de IA que producen mucho código; se complementa
  con chequeos automáticos.
- **Herramienta de duplicados basada en Node (jscpd):** descartada porque el stack del repositorio es
  Python y se prefiere no sumar otro runtime.

## Consecuencias

### Positivas
- Menos defectos repetidos y cambios más baratos: un arreglo se hace en un solo lugar.
- Agregar tipos de comprobante, validadores o salidas no obliga a modificar código estable.

### Negativas
- Se suma `pylint` como dependencia de desarrollo.
- Más disciplina de diseño al inicio (definir puertos antes de implementar el segundo caso).

## Referencias

- [ADR-002: Arquitectura hexagonal](ADR-002-arquitectura-hexagonal.md) — los puertos son el mecanismo de extensión.
- [Estándares de arquitectura](../standards/architecture.md)
- Principio abierto/cerrado (SOLID) · [pylint — duplicate-code](https://pylint.readthedocs.io/en/stable/user_guide/messages/refactor/duplicate-code.html)
