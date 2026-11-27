"""Verifica api/CR-004: todo endpoint registrado figura en el manual de uso (método y ruta)."""

import pytest
from fastapi import FastAPI

from sri_descargas.interfaces.api.app import create_app

from .api_inspection import MANUAL_PATH, operations_missing_in_manual

pytestmark = pytest.mark.integration


def _manual() -> str:
    return MANUAL_PATH.read_text(encoding="utf-8")


def test_el_manual_de_uso_existe() -> None:
    assert MANUAL_PATH.is_file()


@pytest.mark.tc("TC-023")
@pytest.mark.tc("US-015/TC-020")
def test_todo_endpoint_registrado_figura_en_el_manual() -> None:
    assert operations_missing_in_manual(create_app(), _manual()) == []


def test_el_chequeo_detecta_un_endpoint_nuevo_que_falta_en_el_manual() -> None:
    # Control negativo: un endpoint agregado sin documentarlo debe delatarse
    app: FastAPI = create_app()

    @app.post("/v1/endpoint-sin-documentar")
    def endpoint_sin_documentar() -> dict[str, str]:
        return {}

    assert operations_missing_in_manual(app, _manual()) == ["POST /v1/endpoint-sin-documentar"]
