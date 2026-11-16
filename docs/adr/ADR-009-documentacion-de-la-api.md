---
id: ADR-009
status: Accepted
last_update: 2026-11-16
deciders: [Patricio (dueño del producto)]
tags: [api, documentacion, manual, openapi, mantenimiento]
supersedes: null
superseded_by: null
emits: [api/CR-004, api/CR-005, api/CR-006, api/CR-007]
---

# ADR-009: Documentación obligatoria de la API junto con cada endpoint

## Contexto

La API del motor ([ADR-006](ADR-006-api-http-local-fastapi.md)) la usarán otras personas y aplicaciones: la app
de escritorio, desarrolladores que la prueban desde Postman y, más adelante, terceros. Esas personas necesitan saber
para qué sirve cada endpoint, qué datos reciben, con qué tipos y reglas, qué responden y qué errores pueden
aparecer. El contrato técnico de `docs/architecture/` está escrito para quien diseña e implementa, no como guía de
uso, y la documentación que se escribe «después» suele quedar desactualizada o no escribirse. El proyecto lo
desarrollan personas y agentes de IA, que añaden endpoints con rapidez.

## Decisión

La documentación de la API es parte de la definición de terminado de cada endpoint:

- **Manual de uso:** existe un manual para integradores en `docs/manual-api/README.md`, en español, con para qué
  sirve cada endpoint, sus entradas con tipos y reglas, las respuestas, el catálogo de errores y ejemplos
  ejecutables.
- **Mismo cambio:** cada vez que se crea o modifica un endpoint, un campo, un tipo, un estado o un código de error,
  el manual, el contrato técnico (`docs/architecture/api-descargas/`) y la documentación OpenAPI del endpoint se
  actualizan en el mismo cambio.
- **OpenAPI completo:** todo endpoint declara su resumen, descripción, modelos de entrada y de respuesta y ejemplos,
  de modo que `/docs` y `/openapi.json` sirvan como referencia viva.
- **Verificación automática:** pruebas comprueban que todo endpoint registrado y todo código del catálogo de errores
  figuran en el manual, y que todo endpoint tiene su documentación OpenAPI completa.

## Alternativas consideradas

- **Solo OpenAPI generado:** siempre actualizado, pero sin explicación de negocio, flujos, ejemplos de errores ni
  advertencias; insuficiente para quien no conoce el dominio.
- **Documentar al final del proyecto:** se desfasa del código y se omite bajo presión de entrega.

## Consecuencias

### Positivas
- Cualquier persona puede integrar la API sin leer el código ni el diseño interno.
- La documentación no se desfasa: una prueba falla si falta un endpoint o un código de error.

### Negativas
- Cada endpoint exige más trabajo de redacción en el mismo cambio.
- Hay dos fuentes de documentación (manual y contrato técnico) que deben mantenerse coherentes.

## Referencias

- [ADR-006: API HTTP local con FastAPI](ADR-006-api-http-local-fastapi.md)
- [Estándares de API](../standards/api.md)
- [Manual de uso de la API](../manual-api/README.md)
- [Contrato técnico de la API](../architecture/api-descargas/README.md)
