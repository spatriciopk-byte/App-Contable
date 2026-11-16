# Code Review — WI-003-lista-blanca-cors-hosts-dominios

**Veredicto:** ✅ Aprobado — sin hallazgos bloqueantes; tres observaciones menores
**Fecha:** 2026-11-16 19:40
**Rama:** feature/WI-003-lista-blanca-cors-hosts-dominios
**Commit:** 6408fe6
**Modo:** default
**Diff:** main @83fdea8 — 68 archivos, +2333/−252 líneas

## Resumen

Se revisó la lista blanca de CORS, hosts y dominios por ambiente, el guardián de URLs salientes, el rechazo de hosts con `HOST_NOT_ALLOWED` y el traslado de los valores de despliegue a `.env.<ambiente>`. La implementación cumple la intención de WI-003 (AC-001 a AC-013), respeta las capas hexagonales (la regla vive en el dominio, la lectura TOML en infraestructura y el puerto en `application/ports`) y no deja valores de despliegue en el código. Quedan tres observaciones menores que no bloquean.

## Intención detectada

Artefacto [WI-003](../specs/changes/work-items/WI-003-lista-blanca-cors-hosts-dominios/README.md): lista blanca editable por ambiente con orígenes CORS, hosts entrantes y dominios salientes; rechazo de hosts no listados en el formato único de error; guardián de URLs salientes con cliente httpx; el host de escucha debe figurar en la lista; y, por ampliación del usuario, host, puerto y lista sin valores por defecto en el código, definidos en `.env.dev`, `.env.qa` y `.env.prod`.

## Hallazgos

Leyenda de severidad: `🔴` Crítico · `🟠` Mayor · `🟡` Menor · `💡` Sugerencia · `✅` Limpio.

### Análisis semántico (intención)

✅ Limpio. Cada criterio tiene su implementación visible en el diff: el middleware de hosts es el más externo y responde antes de autenticar; CORS solo se registra si hay orígenes; el guardián compara dominios exactos y el cliente lo aplica a cada petición, incluidas las redirecciones; `AppSettings` no tiene valores por defecto y los mensajes nombran la variable o el archivo que falta.

### Arquitectura y diseño

✅ Limpio en lo bloqueante. `Allowlist` valida sus listas al construirse (sin vacíos ni `*`), el adaptador TOML solo traduce el archivo a esa regla y el arranque la carga y la inyecta en `run_server` y `create_app`. Los mensajes de error y de log nombran el dominio o la variable, nunca credenciales ni parámetros de URL.

- 🟡 `[ISO-25010: Fiabilidad]` El middleware de hosts responde también a eventos `websocket` — **Qué:** `interfaces/api/allowed_hosts.py` aplica `error_response` (una respuesta HTTP) cuando el `Host` de un `websocket` no está permitido. **Por qué:** una respuesta HTTP no es válida en un ámbito `websocket` y podría fallar con un error interno. **Impacto:** bajo, la API no expone websockets hoy. **Sugerencia:** limitar el middleware a `http` o cerrar el websocket con `websocket.close` (código 1008).
- 🟡 `[ISO-25010: Compatibilidad]` El preflight rechazado de CORS no usa el formato único de error — **Qué:** cuando un origen no listado hace una petición `OPTIONS`, `CORSMiddleware` de Starlette responde `400` en texto plano. **Por qué:** rompe la regla de `api/CR-002` («toda respuesta de error usa el formato único») para ese caso. **Impacto:** bajo; el navegador ya bloquea la llamada y la respuesta no trae cabeceras CORS. **Sugerencia:** documentarlo como excepción en el manual o envolver el preflight en un manejador propio cuando haya un front real.
- 🟡 `[ISO-25010: Seguridad]` `create_app` sin lista blanca no restringe nada — **Qué:** con `allowlist=None` no se registra ningún middleware. **Por qué:** quien construya la aplicación sin pasar la lista la deja abierta; hoy solo ocurre en pruebas y `run_server` siempre la exige. **Impacto:** bajo, pero es un valor por defecto permisivo. **Sugerencia:** hacer el parámetro obligatorio y que las pruebas pasen `Allowlist(allowed_hosts=("testserver",))`.

### Dimensiones no evaluadas

Ninguna.

### Feedback adicional

- Bien resuelto que las comprobaciones estáticas (`security/CR-005`, `CR-006`, `devops/CR-003`, `CR-004`) se apoyen en los propios archivos en vez de en listas duplicadas en el código.
- 💡 `.env.qa` y `.env.prod` se crearon como copia de dev (host `127.0.0.1`, puerto `8765`, CORS vacío): conviene ajustarlos al desplegar para que no se arrastre el valor de desarrollo por descuido.

## Próximas acciones

Sin acciones pendientes bloqueantes. Opcional: limitar el middleware a `http`, documentar el preflight rechazado y volver obligatoria la lista en `create_app`.

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=d8668655f47e76d71e9410f44e15aa0f865d1a2d · base=83fdea8 · generated=2026-11-16 -->
