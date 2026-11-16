"""Ruta pública ``GET /health``: indica que el servicio está vivo y su versión."""

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict

from sri_descargas import __version__

router = APIRouter(tags=["Salud del servicio"])


class HealthResponse(BaseModel):
    """Respuesta de ``GET /health``."""

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"status": "ok", "version": "0.1.0"}]}
    )

    status: str
    version: str


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Consultar la salud del servicio",
    description=(
        "Indica que el servidor está en marcha y devuelve la versión del motor. No requiere token "
        "y no consulta el SRI, el navegador ni la base local."
    ),
    responses={500: {"description": "Error inesperado (``INTERNAL_ERROR``)."}},
)
def get_health() -> HealthResponse:
    """Devuelve el estado del servicio y la versión del paquete ``sri_descargas``."""
    return HealthResponse(status="ok", version=__version__)
