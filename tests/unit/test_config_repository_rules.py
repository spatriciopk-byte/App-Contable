"""Pruebas estáticas de configuración: archivos de ambiente, literales y dependencias."""

import re
import subprocess
import tomllib
from pathlib import Path

import pytest

from sri_descargas.infrastructure.config.app_settings import (
    ALLOWLIST_ENV_VARIABLE,
    ENVIRONMENT_VARIABLE,
    ENVIRONMENTS,
    HOST_ENV_VARIABLE,
    LISTING_MAX_BYTES_ENV_VARIABLE,
    LOGS_DIR_ENV_VARIABLE,
    OUTPUT_DIR_ENV_VARIABLE,
    PORT_ENV_VARIABLE,
    PROFILES_DIR_ENV_VARIABLE,
    RUNNER_ENV_VARIABLE,
    AppSettings,
)

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "src" / "sri_descargas"
ENV_FILES = [f".env.{environment}" for environment in ENVIRONMENTS]
DEPLOYMENT_VARIABLES = (
    HOST_ENV_VARIABLE,
    PORT_ENV_VARIABLE,
    ALLOWLIST_ENV_VARIABLE,
    OUTPUT_DIR_ENV_VARIABLE,
    LOGS_DIR_ENV_VARIABLE,
    PROFILES_DIR_ENV_VARIABLE,
    LISTING_MAX_BYTES_ENV_VARIABLE,
    RUNNER_ENV_VARIABLE,
)
# Documentos que explican cómo se elige el ambiente (WI-004, AC-006)
ENVIRONMENT_DOCUMENTS = (
    "docs/guia-ejecucion.md",
    "docs/manual-api/README.md",
    "docs/architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md",
    "docs/standards/devops.md",
    "src/sri_descargas/infrastructure/config/app_settings.py",
    *ENV_FILES,
)
# Frases que presentarían a dev como ambiente por omisión
DEFAULT_ENVIRONMENT_PHRASE = re.compile(
    r"por defecto,? `?dev`?|`?dev`? \(por defecto\)|no está definida o vale", re.IGNORECASE
)


def _variables(file_name: str) -> dict[str, str]:
    """Lee las variables ``NOMBRE=valor`` de un archivo de ambiente."""
    values: dict[str, str] = {}
    for line in (ROOT / file_name).read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            name, value = line.split("=", 1)
            values[name] = value
    return values


def _is_ignored(name: str) -> bool:
    result = subprocess.run(["git", "check-ignore", "--quiet", name], cwd=ROOT, check=False)
    return result.returncode == 0


@pytest.mark.tc("WI-003/TC-028")
def test_los_valores_de_despliegue_no_estan_escritos_en_el_codigo() -> None:
    dev = _variables(".env.dev")
    literals = (dev[HOST_ENV_VARIABLE], dev[PORT_ENV_VARIABLE], "config/allowlist")
    offenders = [
        f"{path.relative_to(ROOT)}: {literal}"
        for path in SOURCE.rglob("*.py")
        for literal in literals
        if literal in path.read_text(encoding="utf-8")
    ]

    assert offenders == []


@pytest.mark.tc("WI-003/TC-028")
def test_los_campos_de_la_configuracion_no_tienen_valor_por_defecto() -> None:
    fields = AppSettings.model_fields

    assert set(fields) == {
        "host",
        "port",
        "allowlist_file",
        "output_dir",
        "logs_dir",
        "profiles_dir",
        "runner",
        "listing_max_bytes",
    }
    assert all(field.is_required() for field in fields.values())


@pytest.mark.tc("WI-003/TC-029")
@pytest.mark.parametrize("file_name", ENV_FILES)
def test_archivos_de_ambiente_estan_versionados_sin_secretos_y_documentados(
    file_name: str,
) -> None:
    text = (ROOT / file_name).read_text(encoding="utf-8")
    lines = text.splitlines()

    assert not _is_ignored(file_name)
    assert "SRI_USUARIO" not in text
    assert "SRI_CLAVE" not in text
    assert set(DEPLOYMENT_VARIABLES) <= set(_variables(file_name))
    for variable in DEPLOYMENT_VARIABLES:
        position = next(i for i, line in enumerate(lines) if line.startswith(f"{variable}="))
        assert any(line.startswith("#") and variable in line for line in lines[: position + 1]), (
            f"{file_name}: {variable} sin comentario"
        )
    assert ENVIRONMENT_VARIABLE in text


@pytest.mark.tc("WI-003/TC-029")
def test_dotenv_local_esta_ignorado_y_la_plantilla_de_laboratorio_no() -> None:
    template = (ROOT / ".env.laboratorio.ejemplo").read_text(encoding="utf-8")

    assert _is_ignored(".env")
    assert not _is_ignored(".env.laboratorio.ejemplo")
    # WI-004 (AC-005): ambiente.env es el único archivo donde se elige el ambiente y se versiona
    assert (ROOT / "ambiente.env").is_file()
    assert not _is_ignored("ambiente.env")
    assert not (ROOT / "ambiente.env.ejemplo").exists()
    assert "SRI_USUARIO=" in template


@pytest.mark.tc("WI-003/TC-029")
@pytest.mark.parametrize("file_name", ENV_FILES)
def test_cada_archivo_de_ambiente_apunta_a_su_lista_blanca_existente(file_name: str) -> None:
    allowlist = _variables(file_name)[ALLOWLIST_ENV_VARIABLE]

    assert (ROOT / allowlist).is_file()
    assert allowlist.endswith(f"{file_name.removeprefix('.env.')}.toml")


@pytest.mark.tc("WI-002/TC-012")
def test_pydantic_settings_esta_declarado_en_los_tres_archivos() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    declared = pyproject["project"]["dependencies"]

    assert any(entry.startswith("pydantic-settings") for entry in declared)
    for name in ("requirements.txt", "requirements-dev.txt"):
        lines = (ROOT / name).read_text(encoding="utf-8").splitlines()
        assert any(line.startswith("pydantic-settings==") for line in lines), name


@pytest.mark.tc("WI-003/TC-011")
def test_tomllib_solo_se_importa_en_el_adaptador_de_configuracion() -> None:
    allowed = SOURCE / "infrastructure" / "config" / "toml_allowlist_provider.py"
    offenders = [
        path.relative_to(ROOT).as_posix()
        for path in SOURCE.rglob("*.py")
        if path != allowed and "tomllib" in path.read_text(encoding="utf-8")
    ]

    assert offenders == []


@pytest.mark.tc("WI-003/TC-011")
def test_el_puerto_de_la_lista_blanca_vive_en_application_ports() -> None:
    port = SOURCE / "application" / "ports" / "allowlist_provider.py"
    text = port.read_text(encoding="utf-8")

    assert "class AllowlistProvider(Protocol)" in text
    assert "infrastructure" not in text


@pytest.mark.tc("WI-003/TC-018")
@pytest.mark.parametrize(
    "document",
    [
        "docs/manual-api/README.md",
        "docs/architecture/api-descargas/README.md",
    ],
)
def test_manual_y_contrato_documentan_las_tres_listas(document: str) -> None:
    text = (ROOT / document).read_text(encoding="utf-8")

    for term in ("allowlist.dev.toml", "allowed_origins", "allowed_hosts", "allowed_domains"):
        assert term in text, f"{document} no menciona {term}"


@pytest.mark.tc("WI-003/TC-018")
def test_el_codigo_host_not_allowed_esta_en_el_manual_y_en_el_contrato_de_errores() -> None:
    manual = (ROOT / "docs/manual-api/README.md").read_text(encoding="utf-8")
    contract = (ROOT / "docs/architecture/api-descargas/models/MD-006-error-api.md").read_text(
        encoding="utf-8"
    )

    assert "`HOST_NOT_ALLOWED`" in manual
    assert "`HOST_NOT_ALLOWED`" in contract


@pytest.mark.tc("WI-003/TC-019")
def test_los_criterios_de_la_lista_blanca_tienen_verificacion_enlazada() -> None:
    security = (ROOT / "docs/standards/security.md").read_text(encoding="utf-8")
    api = (ROOT / "docs/standards/api.md").read_text(encoding="utf-8")
    rows = {
        row.split("|")[1].strip(): row
        for text in (security, api)
        for row in text.splitlines()
        if row.startswith("| CR-")
    }
    for criterion in ("CR-005", "CR-006", "CR-008", "CR-009"):
        assert criterion in rows
    pending = [
        name
        for text, criteria in ((security, ("CR-005", "CR-006")), (api, ("CR-008", "CR-009")))
        for name in criteria
        for row in text.splitlines()
        if row.startswith(f"| {name} ") and row.rstrip().endswith("| Pending |")
    ]

    assert pending == []
    assert "ADR-011" in security.split("source_adrs:")[1].splitlines()[0]
    assert "ADR-011" in api.split("source_adrs:")[1].splitlines()[0]


@pytest.mark.parametrize("document", ENVIRONMENT_DOCUMENTS)
def test_la_documentacion_indica_que_el_ambiente_se_elige_en_ambiente_env(document: str) -> None:
    content = (ROOT / document).read_text(encoding="utf-8")

    assert "ambiente.env" in content
    assert not DEFAULT_ENVIRONMENT_PHRASE.search(content)
