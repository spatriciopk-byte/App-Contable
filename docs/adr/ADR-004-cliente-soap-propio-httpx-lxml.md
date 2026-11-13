---
id: ADR-004
status: Accepted
last_update: 2026-11-13
deciders: [Patricio (dueño del producto)]
tags: [api, soap, httpx, lxml, web-service, sri, respx]
supersedes: null
superseded_by: null
emits: [testing/CR-003]
---

# ADR-004: Cliente SOAP propio del web service de autorización (httpx + lxml)

## Contexto

Según [ADR-001](ADR-001-estrategia-obtencion-comprobantes-sri.md), los XML autorizados se obtienen del web
service SOAP público `AutorizacionComprobantesOffline` del SRI (método `autorizacionComprobante`). Se
consume una única operación con un único parámetro (la clave de acceso), en volumen (cientos de claves
por período), con concurrencia limitada, reintentos con backoff y timeouts estrictos, y todo debe caber
en un ejecutable distribuible.

## Decisión

Se implementa un **cliente SOAP propio** en el adaptador `infrastructure/sri_web_service`:

- **httpx** (síncrono y asíncrono) para el transporte HTTP.
- **lxml** para construir el sobre SOAP **a mano**, con el namespace `http://ec.gob.sri.ws.autorizacion`,
  y para leer la respuesta con expresiones XPath basadas en `local-name()` (independientes de los
  prefijos de namespace que use el servidor).

## Alternativas consideradas

- **zeep**: cliente SOAP genérico que genera las llamadas desde el WSDL. Descartado: es más pesado,
  descarga y procesa el WSDL en tiempo de ejecución, su desarrollo es poco activo y aumenta el tamaño del
  ejecutable, todo para consumir una sola operación.

## Consecuencias

### Positivas

- Control total de timeouts, reintentos, backoff y concurrencia (cliente async de httpx).
- Sin descarga de WSDL en ejecución: menos puntos de fallo y arranque más rápido.
- Ejecutable más pequeño (httpx y lxml ya son dependencias del proyecto).
- Se prueba sin internet con **respx** y respuestas grabadas del SRI
  ([testing/CR-003](../standards/testing.md#criterios-de-cumplimiento)).

### Negativas / trade-offs

- Si el SRI cambia el contrato del servicio (namespace, estructura de respuesta), el sobre y las XPath se
  actualizan a mano.
- No hay validación automática contra el WSDL; la corrección se asegura con las respuestas grabadas.

## Referencias

- [ADR-001: Estrategia de obtención de comprobantes del SRI](ADR-001-estrategia-obtencion-comprobantes-sri.md)
- [ADR-002: Arquitectura hexagonal (puertos y adaptadores)](ADR-002-arquitectura-hexagonal.md)
- [Estándares de pruebas](../standards/testing.md) — criterio emitido `testing/CR-003`
- [LAB-001: web service de autorización](../../tests/laboratorios/LAB-001-web-service-autorizacion/README.md)
- [Arquitectura de la solución](../propuestas/arquitectura-solucion.md) — sección "Descarga XML por SOAP (sin librerías)"
- [httpx](https://www.python-httpx.org/) · [lxml](https://lxml.de/) · [respx](https://lundberg.github.io/respx/)
