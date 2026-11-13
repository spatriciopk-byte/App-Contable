# Vuelta 2 — Resolución de la validación externa (Ola 3)

> Registro de procedencia. Fecha: 2026-11-13. Fuente: Patricio (dueño del producto).

Un revisor sin contexto encontró 19 hallazgos (6 de prioridad alta). Decisiones:

| Tema | Decisión |
|---|---|
| Excel con rango de varios meses | **Un Excel por mes**, dentro de la carpeta del mes (decisión de negocio explícita). |
| Resto de hallazgos | El usuario aprobó en bloque ("sí") las propuestas del agente, sin cambios: |

1. **Rutas:** `<destino>` es la carpeta raíz (por defecto `Documentos\AppContable`); dentro, `<identificación>\<AAAA-MM>\` con `xml\`, `pdf\` y `comprobantes_<identificación>_<AAAA-MM>.xlsx`. La identificación es la que ingresa el contador (RUC o cédula).
2. **Excel:** hoja de comprobantes (facturas, NC, ND, liquidaciones) con tipo, fechas, emisor, número, base 0 %, base gravada, % IVA, no objeto, exento, IVA, total y clave; hoja de retenciones (impuesto, código, base, %, valor retenido, documento sustento); hoja de guías; hoja Resumen (por tipo: en listado, descargados, no autorizados, faltantes) y hoja Faltantes (clave, tipo, motivo).
3. **Base local:** una sola base para todos los clientes en `%LOCALAPPDATA%\AppContable\datos\app_contable.db`; el modelo detallado se documenta con `/design-define`.
4. **Conciliación:** estados finales DESCARGADO, NO_AUTORIZADO, FALTANTE (con motivo) e INVÁLIDA; claves válidas = descargados + no autorizados + faltantes. Los no autorizados van al Resumen, no a la hoja de comprobantes.
5. **Motivos y reintento:** `NO_ENCONTRADO`, `RED_AGOTADA`, `FUERA_DE_RANGO`, `XML_INVALIDO`; al terminar, si hay faltantes, la consola pregunta si reintentarlos; repetir el mismo mes también los reintenta.
6. **Meses sin comprobantes:** 0 en el Resumen y en la bitácora; "sin datos" del portal no es error.
7. **Fecha:** el período es por mes de emisión; la conciliación es por clave (a confirmar contra el portal real).
8. **Validaciones:** cédula módulo 10; RUC por tipo (natural, sociedad privada, pública); mes en curso permitido; tipos por menú numerado (Enter = todos); tabla de tipos y códigos en el SRS.
9. **Reintentos:** esperas de 1, 2, 4, 8, 16 y 32 s solo ante tiempo agotado, error de conexión, 5xx o 429; agotados → FALTANTE `RED_AGOTADA`; en el portal, 2 reintentos por paso.
10. **Reanudación:** por clave; los listados se vuelven a consultar siempre.
11. **Sesión:** vigente si al abrir "comprobantes recibidos" no aparece el formulario de login; perfil en `%LOCALAPPDATA%\AppContable\perfiles\<RUC>`; clave incorrecta → mensaje y fin sin reintentar.
12. **RIDE:** según la ficha técnica del SRI, con formato por tipo (factura/NC/ND/liquidación, retención, guía); se verifica comparando con RIDE oficiales.
13. **Medición de rendimiento:** conexión ≥ 10 Mbps, sin errores del SRI, promedio de 3 corridas.
14. **Casos borde:** Excel abierto → se guarda con la hora en el nombre y se avisa; disco lleno → FALLIDO; XML existente no registrado → se registra sin descargar; XML corrupto → FALTANTE `XML_INVALIDO`; Ctrl+C → INTERRUMPIDO con el estado guardado.
15. **Requisito vs. diseño:** Edge, módulo único de selectores y perfil por RUC pasan a Restricciones (2.3).
16. **Usuario final:** el contador (cliente del negocio de Patricio). Se traza `observability/CR-007`.
