---
id: ADR-010
status: Accepted
last_update: 2026-11-16
deciders: [Patricio (dueño del producto)]
tags: [estructura, nomenclatura, enum, configuracion, entorno, env, pydantic-settings, host]
supersedes: null
superseded_by: null
emits: [architecture/CR-007, devops/CR-003, devops/CR-004]
---

# ADR-010: Estructura por tipo de archivo y configuración por entorno

## Contexto

Con la primera historia ya construida aparecen dos fuentes de desorden. Los enum viven en lugares
distintos y con nombres que no dicen qué contienen: `ErrorCode` está en `domain/error_codes.py` y
`TokenValidationResult` dentro del puerto `token_validator.py`, mezclado con el contrato. A medida que
crezca el motor (trabajos, rutas de salida, adaptadores) cada tipo de archivo se dispersará más.

Además, los valores fijos de arranque (host `127.0.0.1`, puerto `8765`) están escritos en el código y
repetidos en mensajes y descripciones. Cambiar uno exige tocar código, y las próximas historias suman
más (carpetas de destino y de logs). La configuración que cambia entre equipos pertenece al entorno, no
al código.

## Decisión

**Estructura por tipo de archivo.** Cada tipo de archivo vive en una carpeta propia dentro de su capa y
su nombre lleva un sufijo que dice qué contiene, para saberlo con solo ver el archivo:

- Todo enum va en una carpeta `enums/` de su capa, en un archivo `<contenido>_enum.py`
  (por ejemplo `domain/enums/error_code_enum.py`).
- El mismo patrón se aplica a los demás tipos cuando existan: utilidades en `utils/` con `*_util.py`, y
  así sucesivamente. La carpeta se crea con el primer archivo de ese tipo, no antes.
- Los nombres van en inglés, en `snake_case` y sin guiones, porque un módulo de Python no admite guiones.

**Configuración por entorno.** Los valores fijos de configuración (host, puerto y las futuras carpetas de
destino y de logs) se definen en variables de entorno y en un archivo `.env` en la raíz, y se cargan con
`pydantic-settings` (gratuito y de código abierto):

- **Enmienda (2026-11-16):** ningún valor de despliegue se escribe en el código. Los valores viven en
  `.env.dev`, `.env.qa` y `.env.prod` (raíz, sin secretos, versionados), elegidos con `SRI_DESCARGAS_ENV`
  (por defecto `dev`); host, puerto y archivo de lista blanca son obligatorios.
- Precedencia: argumento de línea de comandos, luego variable de entorno, luego `.env` local (ignorado
  por git) y luego `.env.<ambiente>`.
- Las credenciales de laboratorio no se mezclan: su plantilla es `.env.laboratorio.ejemplo`.
- El host se lee de `SRI_DESCARGAS_HOST` (hoy `127.0.0.1` en los tres ambientes). **Esto modifica la parte de red de
  [ADR-006](ADR-006-api-http-local-fastapi.md)**, que lo fijaba en `127.0.0.1` sin posibilidad de
  cambio; el resto de ADR-006 sigue vigente. Con el host configurable, un valor distinto de `127.0.0.1`
  expone la API a la red y el token actual acepta cualquier valor no vacío. La regla
  sobre hosts no locales se cierra en [ADR-011](ADR-011-lista-blanca-cors-hosts-dominios.md): el motor
  atiende solo los hosts de la lista `allowed_hosts`. Este ADR queda `Accepted` con la integración de WI-002.

## Alternativas consideradas

- **Solo carpeta `enums/`, sin sufijo:** archivos más cortos, pero al abrir un archivo suelto no se sabe
  qué tipo es. Descartada por el sufijo explícito que pidió el dueño del producto.
- **Mantener el host fijo y mover al entorno solo el puerto:** conserva la garantía de que la API no se
  expone a la red. Descartada por decisión del dueño del producto, que prefiere un único lugar para todo
  valor configurable.
- **`python-dotenv` con validación propia:** menos dependencias, más código a mantener. Descartada: el
  proyecto ya usa `pydantic` y la validación tipada se obtiene casi sin código.

## Consecuencias

### Positivas

- Cada archivo dice qué contiene por su carpeta y su sufijo, y los nuevos tipos siguen el mismo patrón.
- Cambiar un valor de arranque es editar el `.env`, sin tocar código ni volver a empaquetar.
- La configuración queda validada y tipada en un solo lugar.

### Negativas / trade-offs

- Se agrega la dependencia `pydantic-settings` (hay que declararla en `pyproject.toml`,
  `requirements.txt` y `requirements-dev.txt`).
- Se pierde la garantía de diseño de que la API solo escucha en el propio equipo, hasta decidir el
  control sobre hosts no locales; hay que actualizar el SRS-001 y las historias y casos de prueba que
  la afirmaban.
- Mover los enum cambia imports en el código y en las pruebas.

## Referencias

- [ADR-002: Arquitectura hexagonal](ADR-002-arquitectura-hexagonal.md)
- [ADR-006: API HTTP local con FastAPI para invocar el bot](ADR-006-api-http-local-fastapi.md) — su
  regla de host queda modificada por esta decisión.
- [ADR-007: Reutilización de código y diseño abierto a la extensión](ADR-007-reutilizacion-y-extensibilidad.md)
- [ADR-011: Lista blanca editable de orígenes CORS, hosts entrantes y dominios salientes](ADR-011-lista-blanca-cors-hosts-dominios.md)
- [Estándares de arquitectura](../standards/architecture.md) · [Estándares de dependencias y entorno](../standards/devops.md)
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
