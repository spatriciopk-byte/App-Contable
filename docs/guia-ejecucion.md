# Guía de ejecución

Cómo preparar el entorno, activar el `venv`, ejecutar el programa (desarrollo y producción), correr las
pruebas, los laboratorios y las verificaciones de calidad. Todos los comandos son para **Windows** y se
ejecutan **desde la carpeta raíz del proyecto** (`App-Contable`).

> **Estado actual (v0.1.0):** el motor todavía no descarga comprobantes; `sri_descargas` arranca la API
> local (hoy solo `GET /health`; ver el [manual de la API](manual-api/README.md)). La descarga se implementa a partir de [SRS-001](specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md).
> Lo que sí funciona hoy con datos reales es el laboratorio [LAB-001](../tests/laboratorios/LAB-001-web-service-autorizacion/README.md).

---

## 1. Requisitos (una sola vez por equipo)

| Herramienta | Para qué | Cómo comprobarla |
|---|---|---|
| Python **3.12** | Lenguaje del proyecto ([ADR-003](adr/ADR-003-stack-python-pip-venv.md)) | `py -3.12 --version` → `Python 3.12.x` |
| Git | Control de versiones | `git --version` |
| Microsoft Edge | Navegador que controla el bot | Viene con Windows 10/11 |

Si `py -3.12` no responde, instala Python 3.12 con `winget install --id Python.Python.3.12 -e` o desde
python.org. Otras versiones instaladas (p. ej. 3.13) no molestan.

## 2. Preparar el proyecto (primera vez)

```powershell
# 1. Clonar el repositorio (si aún no lo tienes)
git clone https://github.com/spatriciopk-byte/App-Contable.git
cd App-Contable

# 2. Crear el entorno virtual con Python 3.12 en la carpeta .venv
py -3.12 -m venv .venv

# 3. Instalar las dependencias exactas de desarrollo y el proyecto en modo editable
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt -e .

# 4. Activar los ganchos que revisan el código antes de cada commit
.venv\Scripts\pre-commit.exe install

# 5. (Opcional) Preparar las claves reales de prueba del laboratorio
copy tests\laboratorios\LAB-001-web-service-autorizacion\claves_prueba.ejemplo.txt tests\laboratorios\LAB-001-web-service-autorizacion\claves_prueba.txt
```

No hace falta `playwright install`: el bot usa el Microsoft Edge que ya trae Windows.

## 3. Activar y desactivar el entorno virtual (`venv`)

Activar el `venv` hace que `python`, `pytest`, `ruff`, etc. apunten a las versiones del proyecto. Se
activa **en cada terminal nueva**.

| Terminal | Activar | Desactivar |
|---|---|---|
| PowerShell (VS Code, Windows Terminal) | `.venv\Scripts\Activate.ps1` | `deactivate` |
| Símbolo del sistema (cmd) | `.venv\Scripts\activate.bat` | `deactivate` |
| Git Bash | `source .venv/Scripts/activate` | `deactivate` |

Al activarlo, el indicador de la terminal empieza con `(.venv)`. Para comprobarlo:

```powershell
python --version        # Debe mostrar Python 3.12.x
where.exe python        # La primera ruta debe terminar en App-Contable\.venv\Scripts\python.exe
```

**Si PowerShell bloquea `Activate.ps1`** (error «la ejecución de scripts está deshabilitada»), permite
scripts locales solo para tu usuario, una única vez:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

**Sin activar el `venv`** todo funciona igual anteponiendo la ruta: `.venv\Scripts\python.exe`,
`.venv\Scripts\pytest.exe`, etc. El resto de esta guía muestra los comandos **con el `venv` activado** y,
entre paréntesis, la forma sin activar cuando sea útil.

## 4. Ejecutar el programa

### 4.1 Modo desarrollo

Con el `venv` activado:

```powershell
python -m sri_descargas      # (sin activar: .venv\Scripts\python.exe -m sri_descargas)
# o, equivalente, el comando instalado:
sri-descargas

# Otro puerto (por defecto 8765) o solo la versión:
python -m sri_descargas --port 8770
python -m sri_descargas --version
```

Sin argumentos arranca la API local en `http://127.0.0.1:8765` (por defecto solo escucha en el propio equipo;
el host, el puerto y la lista blanca salen de `.env.dev`, `.env.qa` o `.env.prod`, según
`SRI_DESCARGAS_ENV`, que se elige en el archivo `ambiente.env` de la raíz —edite esa línea para cambiar de ambiente— o en el
entorno del proceso, y
no tiene valor por defecto; ambos pueden sobreescribir los demás valores); se
detiene con Ctrl+C. Con `--version` muestra `sri_descargas 0.1.0`. Como el proyecto está instalado en modo editable (`-e .`), cualquier
cambio en `src\sri_descargas\` se usa de inmediato, sin reinstalar.

### 4.2 Modo producción

La versión para el contador será un **ejecutable autocontenido** (`.exe`) que no requiere Python
(NFR-005 del [SRS-001](specs/changes/requirements/SRS-001-descarga-comprobantes-recibidos/README.md)), generado
con PyInstaller. **Todavía no está disponible**: se agregará aquí el comando de empaquetado cuando se
implemente.

Mientras tanto, para probar el programa como en producción (solo dependencias de producción, sin
herramientas de desarrollo), usa un entorno aparte:

```powershell
py -3.12 -m venv .venv-prod
.venv-prod\Scripts\python.exe -m pip install -r requirements.txt
.venv-prod\Scripts\python.exe -m pip install --no-deps .
.venv-prod\Scripts\sri-descargas.exe
```

(`.venv-prod` es solo local; si lo usas, agrégalo a tu `.gitignore` o bórralo al terminar.)

## 5. Pruebas automatizadas

Con el `venv` activado (sin activar: `.venv\Scripts\pytest.exe` en lugar de `pytest`):

| Qué quiero correr | Comando |
|---|---|
| **Todo** (unitarias + integración, con cobertura mínima del 80 %) | `pytest` |
| Solo **unitarias** | `pytest tests\unit` |
| Solo **integración** | `pytest tests\integration` o `pytest -m integration` |
| Un archivo | `pytest tests\unit\test_main.py` |
| Pruebas cuyo nombre contiene una palabra | `pytest -k version` |
| Ver el detalle de cada prueba | `pytest -v` |
| Rápido, sin medir cobertura | `pytest tests\unit --no-cov` |

- La cobertura se mide siempre y **falla por debajo del 80 %**. Al correr solo una parte de las pruebas,
  la cobertura puede bajar del umbral aunque todas pasen: en ese caso agrega `--no-cov`.
- El reporte muestra las líneas sin cubrir (columna `Missing`).
- Las pruebas **nunca** usan internet ni el SRI real: usan respuestas grabadas
  ([estándar de pruebas](standards/testing.md)).

## 6. Laboratorios (pruebas de concepto)

Los laboratorios son experimentos **contra el SRI real**; pytest no los ejecuta. Reglas y lista en
[`tests\laboratorios\README.md`](../tests/laboratorios/README.md).

### LAB-001 — web service de autorización

```powershell
# Todas las claves de claves_prueba.txt, con resumen al final
python tests\laboratorios\LAB-001-web-service-autorizacion\descargar_xml.py

# Una sola clave
python tests\laboratorios\LAB-001-web-service-autorizacion\descargar_xml.py 1011202601179125611500122020060080348185268695313
```

- **Ampliar la prueba:** abre `tests\laboratorios\LAB-001-web-service-autorizacion\claves_prueba.txt` y
  agrega una clave de 49 dígitos por línea (nota opcional después de `#`). Ese archivo **no se sube a
  git** porque contiene datos reales.
- Cada clave hace una consulta al SRI. Los XML y las respuestas quedan en la carpeta `salida\` del
  laboratorio (tampoco se sube a git).

### Crear un laboratorio nuevo

1. Crear `tests\laboratorios\LAB-XXX-slug\` (siguiente número libre).
2. Copiar [`_plantilla\README.md`](../tests/laboratorios/_plantilla/README.md) y completar pregunta e hipótesis.
3. Agregarlo al índice de `tests\laboratorios\README.md`.

## 7. Verificaciones de calidad

Se ejecutan solas antes de cada commit (pre-commit). Para correrlas a mano, con el `venv` activado:

| Verificación | Comando |
|---|---|
| Linter | `ruff check .` (corregir lo automático: `ruff check . --fix`) |
| Formato | `ruff format .` (solo revisar: `ruff format --check .`) |
| Tipos | `mypy` |
| Dependencias entre capas | `lint-imports` |
| Estándares de arquitectura | `python scripts\arch\verify.py` (uno solo: `python scripts\arch\verify.py security`) |
| Todos los ganchos de pre-commit | `pre-commit run --all-files` |

**Antes de dar un cambio por terminado** deben pasar: `pytest`, `ruff check .`, `mypy` y
`python scripts\arch\verify.py`.

## 8. Dependencias

Para agregar o actualizar una librería ([estándar de dependencias](standards/devops.md)):

1. Agregarla con su rango en `pyproject.toml` (`dependencies` para producción o `dev` para desarrollo).
2. Instalar: `python -m pip install -e ".[dev]"`.
3. Congelar las versiones: actualizar `requirements.txt` (producción) y regenerar `requirements-dev.txt`
   con `python -m pip freeze --exclude-editable`, conservando su primera línea de comentario.
4. Comprobar: `python scripts\arch\verify.py devops`.

## 9. Problemas comunes

| Síntoma | Solución |
|---|---|
| `py -3.12` no se reconoce | Instalar Python 3.12 (sección 1). |
| PowerShell no deja ejecutar `Activate.ps1` | `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` |
| `pytest` / `ruff` «no se reconoce» | El `venv` no está activado: actívalo o usa `.venv\Scripts\<herramienta>.exe`. |
| `ModuleNotFoundError: sri_descargas` | Falta instalar el proyecto: `.venv\Scripts\python.exe -m pip install -e .` |
| La cobertura falla al correr solo unas pruebas | Agregar `--no-cov` (sección 5). |
| Las tildes se ven mal en la consola | Los scripts fuerzan UTF-8; si persiste, ejecutar `chcp 65001` antes. |
| Un commit es rechazado por los ganchos | Leer el mensaje, corregir (muchas veces `ruff check . --fix` y `ruff format .`) y volver a hacer commit. |
