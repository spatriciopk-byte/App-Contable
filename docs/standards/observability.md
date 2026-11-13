---
name: Estándares de observabilidad
domain: observability
status: Active
last_update: 2026-11-13
source_adrs: [ADR-005]
tags: [observabilidad, logs, bitacora, trazabilidad, capturas, retencion, lopdp]
---

# Estándares de observabilidad

Reglas de la bitácora de ejecución del bot: qué se registra, dónde, con qué nombres, cuánto tiempo y qué
nunca debe aparecer. Ubicación base: `%LOCALAPPDATA%\AppContable\logs\`.

Comando de verificación (desde la raíz del repositorio):

```powershell
.venv\Scripts\python.exe scripts\arch\verify.py observability
```

## Eventos de la bitácora
**ID:** eventos-bitacora
**Estado:** Active

Cada evento **DEBE** incluir: fecha y hora ISO 8601 con milisegundos y zona horaria, id de ejecución
(8 caracteres hexadecimales), número de paso (`pNN`) y nombre del paso, estado (`OK`, `ERROR`, `CAPTCHA`,
`INICIO`, `FIN`…), detalle y, si existe, la ruta relativa de su captura. Cada ejecución **DEBE** registrar
un evento de inicio y uno de fin con el resultado (`EXITOSO`, `FALLIDO` o `INTERRUMPIDO`) y el último paso
alcanzado; ante una interrupción (cierre, Ctrl+C, excepción no controlada) el evento de fin **DEBE**
escribirse igualmente.

Ejemplo de línea en texto:

```
2026-11-13 15:30:12.482 -05:00 | a3f9c2d1 | RUC 17xxxxxxxx001 | p03 login | OK | Sesión iniciada
2026-11-13 15:30:41.105 -05:00 | a3f9c2d1 | RUC 17xxxxxxxx001 | p05 consulta-2026-10 | ERROR | Tiempo de espera agotado | capturas\20261113-153041-105_a3f9c2d1_p05_consulta-2026-10.png
2026-11-13 15:30:41.300 -05:00 | a3f9c2d1 | RUC 17xxxxxxxx001 | FIN | FALLIDO | Último paso alcanzado: p05 consulta-2026-10
```

### Excepciones
Ninguna.

## Archivos mensuales
**ID:** archivos-mensuales
**Estado:** Active

Los eventos **DEBEN** escribirse en la carpeta del mes `logs\AAAA-MM\`, en dos archivos con el mismo
contenido: `bitacora_AAAA-MM.log` (texto, una línea por evento) y `bitacora_AAAA-MM.jsonl` (JSON Lines,
un objeto por línea, codificación UTF-8). El mes lo determina la fecha del evento. Al iniciar, se
**DEBEN** eliminar las carpetas de meses con más de 12 meses de antigüedad, con su bitácora y sus
capturas.

### Excepciones
Ninguna.

## Capturas de pantalla
**ID:** capturas
**Estado:** Active

El bot **DEBE** tomar una captura de pantalla **solo cuando registra un evento con estado `ERROR`**;
los pasos exitosos y los captchas **NO DEBEN** generar captura (un captcha que no se resuelve a tiempo
termina en un error por tiempo agotado, y ese sí la genera). Cada captura **DEBE** guardarse en
`logs\AAAA-MM\capturas\` con el nombre `AAAAMMDD-HHMMSS-mmm_<ejecucion>_pNN_<paso>.png` (paso en
minúsculas, sin tildes, con guiones) y **DEBE** estar referenciada en el evento de error que la generó.

### Excepciones
Si la captura falla (p. ej. el navegador ya se cerró), el evento **DEBE** registrarse igualmente con el
motivo, sin captura.

## Datos sensibles
**ID:** datos-sensibles
**Estado:** Active

La contraseña del SRI **NO DEBE** aparecer nunca en la bitácora (ni en texto, ni en JSON, ni en el
detalle de una excepción). El RUC o la cédula **DEBEN** mostrarse parcialmente ocultos, conservando los
2 primeros y los 3 últimos dígitos (`17xxxxxxxx001`). El ocultamiento **DEBE** aplicarse en un único
punto (el módulo de bitácora), no en cada llamada.

### Excepciones
Ninguna.

## Salida por la bitácora
**ID:** salida-por-bitacora
**Estado:** Active

El código de producción **NO DEBE** usar `print()`: todo mensaje de diagnóstico pasa por la bitácora.
Se aplica con la regla `T201` de Ruff.

### Excepciones
La interfaz de usuario de consola (`src/sri_descargas/__main__.py` y `src/sri_descargas/interfaces/cli/`)
**PUEDE** usar `print()` para mostrar resultados al usuario. Las pruebas, los scripts de `scripts/` y los
laboratorios quedan fuera de esta regla.

## Criterios de cumplimiento

| ID | Requisito | Descripción | Automatizable | Enfoque | Verificación |
|----|-----------|-------------|---------------|---------|--------------|
| CR-001 | eventos-bitacora | El 100 % de los eventos **DEBE** tener fecha y hora con ms y zona, id de ejecución, número y nombre de paso, estado y ruta de captura si existe | yes | bloqueante | Pending |
| CR-002 | archivos-mensuales | Cada evento **DEBE** escribirse en `logs\AAAA-MM\bitacora_AAAA-MM.log` y `.jsonl` del mes de su fecha, con el mismo contenido | yes | bloqueante | Pending |
| CR-003 | capturas | Solo los eventos `ERROR` **DEBEN** generar captura; el 100 % de las capturas **DEBE** cumplir el patrón `AAAAMMDD-HHMMSS-mmm_<ejecucion>_pNN_<paso>.png`, estar en `capturas\` del mes y estar referenciada en su evento | yes | bloqueante | Pending |
| CR-004 | datos-sensibles | La contraseña **NO DEBE** aparecer en ningún evento (0 apariciones) y el RUC **DEBE** mostrarse como `NNxxxxxxxxNNN` | yes | bloqueante | Pending |
| CR-005 | archivos-mensuales | Al iniciar **DEBEN** quedar 0 carpetas de meses con más de 12 meses de antigüedad | yes | bloqueante | Pending |
| CR-006 | eventos-bitacora | El 100 % de las ejecuciones **DEBE** tener evento de inicio y de fin (`EXITOSO`/`FALLIDO`/`INTERRUMPIDO`) con el último paso alcanzado | yes | bloqueante | Pending |
| CR-007 | salida-por-bitacora | `src/` **NO DEBE** usar `print()` fuera de la interfaz de consola (regla Ruff `T201` activa) | yes | bloqueante | [checks/observability.py](../../scripts/arch/checks/observability.py) |

Los criterios `CR-001` a `CR-006` se verifican con las pruebas pytest del módulo de bitácora; su
verificación se enlazará aquí cuando se implemente.

## Referencias

- [ADR-005: Bitácora mensual con capturas para la trazabilidad del bot](../adr/ADR-005-bitacora-trazabilidad-bot.md) — origen de `CR-001` a `CR-007`.
- [Estándares de seguridad](security.md) — credenciales y datos fuera del control de versiones.
- [Runner de validaciones de arquitectura](../../scripts/arch/README.md)
- [Ruff — T201 (print)](https://docs.astral.sh/ruff/rules/print/) · [JSON Lines](https://jsonlines.org/)
