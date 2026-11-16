"""Fábrica de la aplicación FastAPI: errores, rutas, validador de tokens y lista blanca."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sri_descargas import __version__
from sri_descargas.application.ports.token_validator import TokenValidator
from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.infrastructure.auth.any_token_validator import AnyTokenValidator
from sri_descargas.infrastructure.config.app_settings import AppSettings
from sri_descargas.interfaces.api.allowed_hosts import AllowedHostsMiddleware
from sri_descargas.interfaces.api.errors import register_error_handlers
from sri_descargas.interfaces.api.routers import health


def create_app(
    token_validator: TokenValidator | None = None,
    settings: AppSettings | None = None,
    allowlist: Allowlist | None = None,
) -> FastAPI:
    """Crea la aplicación de la API local.

    Args:
        token_validator: Validador de tokens; por defecto el que acepta cualquier token no vacío.
            Se inyecta para poder sustituirlo por la validación real o por uno simulado.
        settings: Configuración de arranque; si se omite, la descripción no menciona host ni puerto.
        allowlist: Lista blanca de orígenes CORS y hosts. El arranque siempre la inyecta; sin ella
            (solo en pruebas) no se aplica ninguna restricción de host y no se habilita CORS.

    Returns:
        La aplicación lista para ejecutarse con uvicorn o para probarse con ``TestClient``.
    """
    app = FastAPI(
        title="Motor de descargas SRI",
        version=__version__,
        description=(
            "API local para descargar los comprobantes electrónicos recibidos del SRI. "
            f"{_listening_text(settings)}"
            "Los endpoints, salvo /health, exigen un token Bearer."
        ),
    )
    app.state.token_validator = token_validator or AnyTokenValidator()
    register_error_handlers(app)
    app.include_router(health.router)
    if allowlist is not None:
        _apply_allowlist(app, allowlist)
    return app


def _listening_text(settings: AppSettings | None) -> str:
    """Frase de la descripción de OpenAPI con el host y el puerto configurados, si se conocen."""
    if settings is None:
        return "Escucha en el host y el puerto configurados. "
    return f"Escucha en {settings.host}:{settings.port}. "


def _apply_allowlist(app: FastAPI, allowlist: Allowlist) -> None:
    """Aplica la lista blanca: CORS solo a los orígenes listados y rechazo de hosts no listados."""
    if allowlist.allowed_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=list(allowlist.allowed_origins),
            allow_methods=["GET", "POST", "DELETE"],
            allow_headers=["Authorization", "Content-Type"],
        )
    # Se agrega al final para quedar como el middleware más externo y rechazar antes que CORS
    app.add_middleware(AllowedHostsMiddleware, allowlist=allowlist)
