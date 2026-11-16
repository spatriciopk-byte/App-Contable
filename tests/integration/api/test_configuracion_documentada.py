"""Verifica que la API documenta la configuración por entorno y no fija host ni puerto."""

from pathlib import Path

import pytest

from sri_descargas.infrastructure.config.app_settings import (
    DEFAULT_HOST,
    DEFAULT_PORT,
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


@pytest.mark.tc("WI-002/TC-013")
def test_manual_documenta_los_valores_por_defecto() -> None:
    text = (ROOT / "docs/manual-api/README.md").read_text(encoding="utf-8")

    assert f"`{DEFAULT_HOST}`" in text
    assert f"`{DEFAULT_PORT}`" in text


@pytest.mark.tc("WI-002/TC-013")
def test_la_descripcion_de_openapi_refleja_el_host_y_el_puerto_configurados() -> None:
    app = create_app(settings=AppSettings(host="localhost", port=9100))

    assert "localhost:9100" in app.description
    assert DEFAULT_HOST not in app.description
