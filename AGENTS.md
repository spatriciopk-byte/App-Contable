# Fuentes de contexto

- @docs/adr/README.md — Índice de decisiones arquitectónicas
- @docs/standards/README.md — Índice de estándares de arquitectura
- @README.md — Acerca del proyecto

# Reglas generales

- **Idioma:** todo en español: comentarios, docstrings, mensajes al usuario, logs, documentación, especificaciones y descripciones de commits. Los identificadores (clases, funciones, variables, constantes, módulos) van siempre en inglés, también los del dominio, sin tildes ni ñ. Todo archivo `.py` de `src/`, `tests/` y `scripts/` empieza con un docstring de módulo en español (1 a 3 líneas) que resume su contenido. Los laboratorios existentes (`LAB-001` a `LAB-003`) no se modifican; los nuevos cumplen estos estándares.
- **Reutilización y extensibilidad:** antes de crear una función o clase, buscar si ya existe una equivalente y reutilizarla; no duplicar código. Los puntos de variación (tipos de comprobante, validadores, adaptadores, salidas) se extienden por puertos, inyección o registros, sin cadenas de `if/elif` por tipo (ADR-007, estándar de arquitectura).
- **Documentación de la API:** cada endpoint nuevo o modificado actualiza en el mismo cambio el manual de uso (`docs/manual-api/README.md`: para qué sirve, entradas con tipos, respuestas, errores y ejemplos), el contrato técnico de `docs/architecture/api-descargas/` y su documentación OpenAPI (ADR-009, estándar de API).
- **Desarrollo guiado por especificaciones (SDD):** no se escribe código de producción en `src/` sin una especificación en `docs/specs/changes/` (historia `US-XXX` con tareas `TK-XXX`, o tarea de mantenimiento `WI-XXX`). Flujo: `/requirement-refine` → `/work-define` → `/work-plan` → `/work-implement` → `/quality-check` → `/work-integrate`.
- **Mapa del repositorio:**
  - `src/sri_descargas/` — código de producción (arquitectura hexagonal: `domain/`, `application/ports/`, `application/use_cases/`, `infrastructure/`, `interfaces/`).
  - `tests/unit/`, `tests/integration/` — pruebas automatizadas; `tests/integration/fixtures/` guarda respuestas grabadas del SRI (anonimizadas).
  - `tests/laboratorios/LAB-XXX-slug/` — pruebas de concepto. No son código de producción: `src/` nunca importa de ellos; su aprendizaje se reescribe con pruebas. Al abrir uno nuevo, copiar `tests/laboratorios/_plantilla/README.md` y añadirlo al índice de `tests/laboratorios/README.md`.
  - `docs/specs/` — especificaciones (changes / current / archived); `docs/adr/` y `docs/standards/` — decisiones y normas; `docs/architecture/` — documentación técnica por capability; `docs/propuestas/` — propuestas iniciales de negocio y arquitectura (contexto, no normativas).
- **Comandos (Windows, desde la raíz, con el entorno `.venv`; guía completa en `docs/guia-ejecucion.md`):**
  - Preparar entorno nuevo: `py -3.12 -m venv .venv` y `.venv\Scripts\python.exe -m pip install -r requirements-dev.txt -e .` y `.venv\Scripts\pre-commit.exe install`
  - Pruebas + cobertura: `.venv\Scripts\pytest.exe`
  - Linter / formato / tipos: `.venv\Scripts\ruff.exe check .` · `.venv\Scripts\ruff.exe format .` · `.venv\Scripts\mypy.exe`
  - Capas: `.venv\Scripts\lint-imports.exe` · Validaciones de arquitectura (todos los estándares): `.venv\Scripts\python.exe scripts\arch\verify.py`
  - Antes de dar un cambio por terminado, ejecutar pruebas, Ruff, mypy y `scripts\arch\verify.py`; todo debe pasar.
  - Ejecutar el motor: `.venv\Scripts\python.exe -m sri_descargas`
- **Dependencias:** se declaran en `pyproject.toml` (rangos) y se congelan en `requirements.txt` (producción) y `requirements-dev.txt` (desarrollo). Al añadir o actualizar una, actualizar los tres archivos. Solo herramientas gratuitas y de código abierto.
- **Privacidad (LOPDP):** nunca versionar credenciales del SRI, `.env`, ni comprobantes, RUC, cédulas o nombres reales de contribuyentes. Las credenciales se usan solo en el equipo del cliente y nunca se envían a servidores propios ni se escriben en logs.
- **Credenciales de prueba (solo desarrollo):** los laboratorios leen `SRI_USUARIO` y `SRI_CLAVE` de `%USERPROFILE%\.app-contable\.env` (fuera de OneDrive y del repositorio; plantilla `.env.laboratorio.ejemplo`). Nunca copiar ese archivo al proyecto, ni su contenido a código, logs, memoria o mensajes. Es una excepción de desarrollo: el programa del contador nunca guarda claves (NFR-004 de SRS-001).
- **SRI:** usar el portal SRI en Línea solo para obtener el listado de claves de acceso, y el web service de autorización para los XML. No usar servicios de resolución de captcha; el captcha lo resuelve el usuario. Respetar concurrencia limitada y reintentos con espera creciente.
- **Bitácora del bot:** todo paso del bot se registra en la bitácora mensual; captura de pantalla solo en eventos de error (ver ADR-005 y el estándar de observabilidad). No usar `print()` en `src/` fuera de la interfaz de consola; nunca registrar la contraseña y mostrar el RUC parcialmente oculto.
- **Commits:** Conventional Commits con descripción en español; preguntar y esperar confirmación explícita del usuario antes de cada commit, push o cualquier acción sobre el repositorio remoto (GitHub). Remoto: `origin` → https://github.com/spatriciopk-byte/App-Contable, rama `main`.
- **Confirmación previa:** antes de ejecutar una acción con efecto (crear o modificar archivos del proyecto, instalar dependencias, commits, push, invocar un flujo SDD), describir lo que se hará y esperar la confirmación del usuario.

# Stack tecnológico

- **Lenguaje:** Python 3.12 (`requires-python >=3.12,<3.13`), paquete `sri_descargas` con diseño `src/`, instalado en modo editable.
- **Gestor de paquetes / build:** pip + venv (`.venv/`), `pyproject.toml` (PEP 621, backend setuptools), versiones congeladas en `requirements.txt` y `requirements-dev.txt`.
- **Dependencias principales:** `httpx` 0.28 (cliente HTTP para el web service SOAP del SRI), `lxml` 6.1 (construcción y lectura de XML), `playwright` 1.65 (automatización del portal SRI en Línea con el Microsoft Edge del sistema, `channel="msedge"`).
- **Calidad:** Ruff 0.17 (linter + formateador; reglas E, W, F, I, N, UP, B, SIM, D con docstrings estilo Google y TID para importaciones prohibidas; longitud de línea 100), mypy 2.4 en modo `strict`, import-linter 2.16 (contrato `dominio-aislado`), pylint 4 (solo la regla `duplicate-code`), detect-secrets 1.5 (línea base `.secrets.baseline`), pre-commit 4.7 (ruff, mypy, detect-secrets e import-linter antes de cada commit).
- **Validaciones de arquitectura:** runner propio en Python `scripts/arch/verify.py` con un archivo de checks por estándar en `scripts/arch/checks/`.
- **Pruebas:** pytest 9.2 con suites `tests/unit` (unitarias) y `tests/integration` (integración con respuestas grabadas del SRI y HTTP simulado con respx 0.23, marcador `integration`); pytest-cov 7.1 con cobertura mínima del 80 % (incluye ramas) sobre `sri_descargas`, excluyendo el adaptador `infrastructure/sri_portal`. Los laboratorios (`tests/laboratorios/`) quedan fuera de pytest, Ruff, mypy y la cobertura.
- **Empaquetado futuro:** ejecutable para Windows (herramienta por decidir en un ADR).
