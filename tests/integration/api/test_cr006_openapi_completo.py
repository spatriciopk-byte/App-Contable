"""Verifica api/CR-006: todo endpoint tiene su documentación OpenAPI completa."""

import pytest
from fastapi import FastAPI
from pydantic import BaseModel

from sri_descargas.interfaces.api.app import create_app

from .api_inspection import openapi_problems

pytestmark = pytest.mark.integration


class _Respuesta(BaseModel):
    valor: str


@pytest.mark.tc("TC-023")
@pytest.mark.tc("US-015/TC-020")
def test_todo_endpoint_tiene_resumen_descripcion_modelo_y_ejemplo() -> None:
    assert openapi_problems(create_app()) == []


def test_el_chequeo_detecta_un_endpoint_sin_documentar() -> None:
    # Control negativo: un endpoint sin resumen, descripción ni ejemplo debe delatarse
    app: FastAPI = create_app()

    @app.get("/sin-documentar", response_model=_Respuesta)
    def sin_documentar() -> _Respuesta:
        return _Respuesta(valor="x")

    problemas = openapi_problems(app)

    assert any("GET /sin-documentar: falta description" in p for p in problemas)
    assert any(
        "GET /sin-documentar: la respuesta 200 necesita modelo y ejemplo" in p for p in problemas
    )
