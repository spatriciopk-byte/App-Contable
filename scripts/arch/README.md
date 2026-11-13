# Validaciones de arquitectura (fitness functions)

Comprueban automáticamente que el repositorio cumple los criterios (`CR-XXX`) de los estándares de
[`docs/standards/`](../../docs/standards/README.md).

```powershell
# Todos los estándares (desde la raíz del repositorio)
.venv\Scripts\python.exe scripts\arch\verify.py

# Solo uno
.venv\Scripts\python.exe scripts\arch\verify.py security
```

## Estructura

```
scripts/arch/
├── verify.py           # Runner: ejecuta checks/<slug>.py (todos o los indicados) e imprime un resumen
├── lib/protocolo.py    # Utilidades compartidas: clase Estandar (check/terminar) y lectura de configuración
└── checks/
    ├── architecture.py # Un archivo por ESTÁNDAR (nombre = slug del archivo en docs/standards/)
    ├── devops.py
    └── security.py
```

## Contrato

- Cada chequeo imprime una línea por criterio: `PASS|FAIL|WARN <slug>/CR-XXX — descripción: detalle`.
- Un criterio `bloqueante` que falla imprime `FAIL` y el archivo termina con código 1; un criterio
  `warning` imprime `WARN` y no cambia el código de salida.
- `verify.py` termina con código 0 salvo que algún criterio bloqueante falle. Descubre los archivos de
  `checks/` solo: no hay que editarlo al añadir un estándar.
- Cuando una herramienta ya es compuerta propia del proyecto (Ruff, pytest, pre-commit), el chequeo
  **audita su configuración** (que la regla o el umbral estén activos), no la vuelve a ejecutar.

## Añadir un criterio

1. Escribir el `CR-XXX` en la tabla «Criterios de cumplimiento» del estándar.
2. Añadir en `checks/<slug>.py` una función con un comentario de trazabilidad
   (`# <slug>/CR-XXX — descripción`) y registrarla con
   `estandar.check("CR-XXX", "bloqueante" | "warning", "descripción", funcion)`.
3. Enlazar el archivo de checks en la columna «Verificación» del criterio.
