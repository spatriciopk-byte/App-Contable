"""Fábrica de la aplicación FastAPI: registra errores, rutas y el validador de tokens inyectado."""

from fastapi import FastAPI

from sri_descargas import __version__
from sri_descargas.application.ports.token_validator import TokenValidator
from sri_descargas.infrastructure.auth.any_token_validator import AnyTokenValidator
from sri_descargas.interfaces.api.errors import register_error_handlers
from sri_descargas.interfaces.api.routers import health


def create_app(token_validator: TokenValidator | None = None) -> FastAPI:
    """Crea la aplicación de la API local.

    Args:
        token_validator: Validador de tokens; por defecto el que acepta cualquier token no vacío.
            Se inyecta para poder sustituirlo por la validación real o por uno simulado.

    Returns:
        La aplicación lista para ejecutarse con uvicorn o para probarse con ``TestClient``.
    """
    app = FastAPI(
        title="Motor de descargas SRI",
        version=__version__,
        description=(
            "API local para descargar los comprobantes electrónicos recibidos del SRI. "
            "Escucha solo en 127.0.0.1. Los endpoints, salvo /health, exigen un token Bearer."
        ),
    )
    app.state.token_validator = token_validator or AnyTokenValidator()
    register_error_handlers(app)
    app.include_router(health.router)
    return app
