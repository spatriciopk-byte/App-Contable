"""Verifica api/CR-001: todo endpoint salvo /health exige un token Bearer (401 sin token)."""

import pytest
from fastapi import FastAPI

from sri_descargas.interfaces.api.app import create_app

from .api_inspection import (
    PUBLIC_OPERATIONS,
    api_operations,
    operations_without_bearer_protection,
)

pytestmark = pytest.mark.integration


@pytest.mark.tc("TC-006")
def test_toda_ruta_no_publica_responde_401_token_missing_sin_token() -> None:
    assert operations_without_bearer_protection(create_app()) == []


def test_la_inspeccion_descubre_las_rutas_de_los_routers_incluidos() -> None:
    # Si la inspección no encontrara rutas, todas las verificaciones de CR serían vacuas
    assert ("GET", "/health") in api_operations(create_app())


@pytest.mark.tc("TC-003")
def test_la_unica_ruta_publica_es_get_health() -> None:
    assert {("GET", "/health")} == PUBLIC_OPERATIONS


def test_el_chequeo_detecta_una_ruta_nueva_sin_proteccion() -> None:
    # Control negativo: una ruta agregada sin la dependencia Bearer debe delatarse
    app: FastAPI = create_app()

    @app.get("/sin-proteccion")
    def ruta_sin_proteccion() -> dict[str, str]:
        return {"ok": "si"}

    assert operations_without_bearer_protection(app) == ["GET /sin-proteccion"]
