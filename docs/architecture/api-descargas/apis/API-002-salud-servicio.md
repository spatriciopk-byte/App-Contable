# API-002: Salud del servicio

Comprobación pública de que el servidor local está vivo y de su versión (FR-021 del
[SRS-001](../../../specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md)), sin prefijo de
versión del API. La usa la aplicación consumidora antes de crear trabajos o tras arrancar el ejecutable. No informa
el estado de ningún trabajo ([API-001](API-001-trabajos-descarga.md)).

## Operaciones

| Ancla | Método y ruta | Operación | Descripción |
| ----- | ------------- | --------- | ----------- |
| [#get-health](#get-health) | `GET /health` | Consultar salud del servicio | Indica que el servicio está vivo y su versión |

---

<a id="get-health"></a>
### `GET /health` — Consultar salud del servicio

Responde si el servidor HTTP está en marcha y la versión del motor. No requiere token ni toca el SRI, el navegador ni
la base local.

**Request**

Sin parámetros. Si llega una cabecera `Authorization`, se ignora.

**Responses**

| Código | Condición | Cuerpo |
| ------ | --------- | ------ |
| 200 | Servicio en marcha | `{ "status": "ok", "version": string }` — `version` es la versión del paquete `sri_descargas` (`__version__`, p. ej. `0.1.0`) |
| 500 | `INTERNAL_ERROR` | [MD-006](../models/MD-006-error-api.md) |

```json
{ "status": "ok", "version": "0.1.0" }
```

## Notas

- **Autenticación:** pública, sin `Authorization` (excepción del estándar [`api/autenticacion-bearer`](../../../standards/api.md)).
- No expone datos del cliente ni del trabajo en curso.
- Ruta sin `/v1`: la comprobación de salud no se versiona con el contrato de trabajos.
