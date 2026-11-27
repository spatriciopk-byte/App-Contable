"""Verifica que la API documenta la configuración por entorno y no fija host ni puerto."""

from pathlib import Path

import pytest

from sri_descargas.domain.enums.runner_kind_enum import RunnerKind
from sri_descargas.infrastructure.config.app_settings import (
    ALLOWLIST_ENV_VARIABLE,
    ENVIRONMENT_VARIABLE,
    HOST_ENV_VARIABLE,
    PORT_ENV_VARIABLE,
    AppSettings,
)
from sri_descargas.interfaces.api.app import create_app

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[3]
VARIABLES = (HOST_ENV_VARIABLE, PORT_ENV_VARIABLE)


@pytest.mark.tc("WI-002/TC-013")
@pytest.mark.parametrize(
    "document",
    [
        "docs/manual-api/README.md",
        "docs/architecture/api-descargas/apis/API-001-trabajos-descarga.md",
        "docs/architecture/api-descargas/flows/FL-001-ciclo-vida-trabajo.md",
    ],
)
def test_manual_y_contrato_describen_las_variables_de_entorno(document: str) -> None:
    text = (ROOT / document).read_text(encoding="utf-8")

    for variable in VARIABLES:
        assert variable in text, f"{document} no menciona {variable}"


@pytest.mark.tc("WI-003/TC-029")
def test_manual_documenta_los_ambientes_y_sus_archivos() -> None:
    text = (ROOT / "docs/manual-api/README.md").read_text(encoding="utf-8")

    for term in (ENVIRONMENT_VARIABLE, ALLOWLIST_ENV_VARIABLE, ".env.dev", ".env.qa", ".env.prod"):
        assert term in text, f"el manual no menciona {term}"


@pytest.mark.tc("WI-002/TC-013")
def test_la_descripcion_de_openapi_refleja_el_host_y_el_puerto_configurados() -> None:
    settings = AppSettings(
        host="localhost",
        port=9100,
        allowlist_file=Path("lista.toml"),
        output_dir=Path("salida"),
        logs_dir=Path("bitacora"),
        profiles_dir=Path("perfiles"),
        runner=RunnerKind.SIMULATED,
        listing_max_bytes=5_242_880,
    )

    app = create_app(settings=settings)

    assert "localhost:9100" in app.description


@pytest.mark.tc("WI-002/TC-013")
def test_sin_configuracion_la_descripcion_no_menciona_ningun_host_ni_puerto() -> None:
    app = create_app()

    assert "host y el puerto configurados" in app.description
