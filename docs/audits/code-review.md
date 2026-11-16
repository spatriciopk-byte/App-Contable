# Code Review — WI-002-configuracion-por-environment

**Veredicto:** ✅ Aprobado — sin hallazgos bloqueantes; dos observaciones menores
**Fecha:** 2026-11-16 14:30
**Rama:** feature/WI-002-configuracion-por-environment
**Commit:** 6f2830d
**Modo:** default
**Diff:** main @793d43e — 23 archivos, +572/−179 líneas

## Resumen

Se revisó el cambio que reemplaza el host y el puerto fijos por una clase de configuración cargada del entorno y del `.env`, con sus pruebas y su documentación. La implementación cumple la intención de WI-002 (AC-001 a AC-009), respeta las capas hexagonales y no deja literales de configuración fuera de la clase. Quedan dos observaciones menores que no bloquean.

## Intención detectada

Artefacto [WI-002](../specs/changes/work-items/WI-002-configuracion-por-environment/README.md) (rama `feature/WI-002-…`): leer `SRI_DESCARGAS_HOST` y `SRI_DESCARGAS_PORT` del entorno o de un `.env` con la precedencia `--port` > entorno > `.env` > defecto, fallar con código 1 ante valores inválidos nombrando la variable, aceptar solo hosts locales mientras no exista la lista blanca de WI-003 (AC-009), y documentarlo.

## Hallazgos

Leyenda de severidad: `🔴` Crítico · `🟠` Mayor · `🟡` Menor · `💡` Sugerencia · `✅` Limpio.

### Análisis semántico (intención)

✅ Limpio. Cada criterio de aceptación tiene su implementación visible en el diff: la precedencia se apoya en el orden de fuentes de pydantic-settings con el argumento como parámetro de inicialización; la validación del host y del puerto vive en validadores que nombran la variable; los literales por defecto quedan solo en `infrastructure/config/app_settings.py`; la validación transitoria del host local está acotada y documentada como reemplazable por WI-003.

### Arquitectura y diseño

✅ Limpio en lo bloqueante. La dependencia apunta hacia adentro (`interfaces` importa `infrastructure.config`, igual que ya hacía con `infrastructure.auth`), el dominio sigue aislado y `create_app`/`run_server` reciben la configuración por parámetro en lugar de leer el entorno por su cuenta. Los mensajes de error no repiten el valor recibido, así que no se filtran datos del `.env`.

- 🟡 `[ISO-25010: Mantenibilidad]` Uso de `AppSettings.model_construct()` sin explicación — **Qué:** `interfaces/api/app.py` crea la configuración por defecto con `model_construct()` para no leer el entorno. **Por qué:** es un detalle de pydantic poco conocido; quien lo lea puede pensar que es un descuido y cambiarlo por `AppSettings()`, que sí leería el entorno y el `.env` y haría la descripción de OpenAPI dependiente del equipo. **Impacto:** bajo, localizado en un archivo. **Sugerencia:** añadir un comentario de una línea («sin leer el entorno») o exponer una función `default_app_settings()` en el módulo de configuración.
- 🟡 `[ISO-25010: Seguridad]` Una sola plantilla para dos destinos de copia — **Qué:** `.env.ejemplo` mezcla la configuración del motor (se copia a `.env` en la carpeta de ejecución, que en este proyecto está dentro de OneDrive) con las credenciales de laboratorio (que deben ir en `%USERPROFILE%\.app-contable\.env`, fuera de OneDrive). **Por qué:** quien copie el archivo completo a `.env` verá `SRI_USUARIO=` y `SRI_CLAVE=` vacíos y podría completarlos en un archivo que se sincroniza a la nube. **Impacto:** riesgo de privacidad (LOPDP) bajo pero real; los comentarios ya lo advierten. **Sugerencia:** separar la plantilla en dos archivos (`.env.ejemplo` para el motor y `.env.laboratorio.ejemplo` para credenciales) o repetir la advertencia junto a las variables de credenciales.

### Dimensiones no evaluadas

Ninguna.

### Feedback adicional

- Bien resuelta la prueba estática de AC-004 (busca los literales por defecto en `src/` y usa las constantes del propio módulo como fuente), y las pruebas de precedencia están aisladas con un fixture que limpia el entorno y cambia de carpeta.
- 💡 Las pruebas que construyen `AppSettings(port=…)` leen el `.env` de la carpeta actual; si un desarrollador tiene uno inválido en la raíz, fallarían por causa ajena. Pasar `_env_file=None` en esas pruebas las aislaría del equipo.

## Próximas acciones

Sin acciones pendientes bloqueantes. Opcional: comentar `model_construct()`, separar la plantilla de credenciales y aislar las pruebas del `.env` local.

## Justificaciones aceptadas

Ninguna.

<!-- code-review:verdict=APPROVED · mode=default · fingerprint=7fa1ef43e0eb8ce79f17aa2103c45054627a35b2 · base=793d43e · generated=2026-11-16 -->
