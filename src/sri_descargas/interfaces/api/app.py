"""Fábrica de la aplicación FastAPI: errores, rutas, validador de tokens y lista blanca."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sri_descargas import __version__
from sri_descargas.application.ports.audit_log import AuditLog
from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_runner import JobRunner
from sri_descargas.application.ports.job_scheduler import JobScheduler
from sri_descargas.application.ports.key_state_repository import KeyStateRepository
from sri_descargas.application.ports.token_validator import TokenValidator
from sri_descargas.application.use_cases.cancel_download_job import CancelDownloadJob
from sri_descargas.application.use_cases.create_download_from_listing import (
    CreateDownloadFromListing,
)
from sri_descargas.application.use_cases.create_download_job import CreateDownloadJob
from sri_descargas.application.use_cases.get_download_job import GetDownloadJob
from sri_descargas.application.use_cases.retry_missing_keys import RetryMissingKeys
from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.domain.enums.runner_kind_enum import RunnerKind
from sri_descargas.infrastructure.auth.any_token_validator import AnyTokenValidator
from sri_descargas.infrastructure.background_job_executor import BackgroundJobExecutor
from sri_descargas.infrastructure.config.app_settings import (
    DEFAULT_LISTING_MAX_BYTES,
    AppSettings,
)
from sri_descargas.infrastructure.logging.monthly_audit_log import MonthlyAuditLog
from sri_descargas.infrastructure.memory.in_memory_job_repository import InMemoryJobRepository
from sri_descargas.infrastructure.memory.in_memory_key_state_repository import (
    InMemoryKeyStateRepository,
)
from sri_descargas.infrastructure.real_runner_factory import build_real_job_runner
from sri_descargas.infrastructure.simulation.simulated_job_runner import SimulatedJobRunner
from sri_descargas.infrastructure.sri_portal.playwright_screenshot_capturer import (
    PlaywrightScreenshotCapturer,
)
from sri_descargas.infrastructure.system_clock import SystemClock
from sri_descargas.interfaces.api.allowed_hosts import AllowedHostsMiddleware
from sri_descargas.interfaces.api.errors import register_error_handlers
from sri_descargas.interfaces.api.listing_size_limit import ListingSizeLimitMiddleware
from sri_descargas.interfaces.api.routers import downloads, health


def create_app(
    token_validator: TokenValidator | None = None,
    settings: AppSettings | None = None,
    allowlist: Allowlist | None = None,
    job_runner: JobRunner | None = None,
    job_scheduler: JobScheduler | None = None,
    clock: Clock | None = None,
    audit_log: AuditLog | None = None,
    key_states: KeyStateRepository | None = None,
) -> FastAPI:
    """Crea la aplicación de la API local.

    Args:
        token_validator: Validador de tokens; por defecto el que acepta cualquier token no vacío.
            Se inyecta para poder sustituirlo por la validación real o por uno simulado.
        settings: Configuración de arranque; si se omite, la descripción no menciona host ni puerto.
        allowlist: Lista blanca de orígenes CORS y hosts. El arranque siempre la inyecta; sin ella
            (solo en pruebas) no se aplica ninguna restricción de host y no se habilita CORS.
        job_runner: Ejecutor de trabajos. Si se omite, lo elige ``settings.runner``: el real (portal
            y web service del SRI) o el simulado; sin ``settings`` (solo en pruebas), el simulado.
        job_scheduler: Programador de trabajos; por defecto ejecuta cada trabajo en un hilo.
        clock: Reloj; por defecto el del sistema. Se inyecta para fijar la fecha de hoy en pruebas.
        audit_log: Bitácora de ejecuciones; por defecto la mensual en ``settings.logs_dir``. Sin
            ``settings`` ni bitácora (solo en pruebas) las ejecuciones no se registran.
        key_states: Estado de las claves por cliente y trabajo; por defecto en memoria. Se inyecta
            para que un ejecutor de prueba comparta el estado con el reintento.

    Returns:
        La aplicación lista para ejecutarse con uvicorn o para probarse con ``TestClient``.
    """
    app = FastAPI(
        lifespan=_interrupt_jobs_on_shutdown,
        title="Motor de descargas SRI",
        version=__version__,
        description=(
            "API local para descargar los comprobantes electrónicos recibidos del SRI. "
            f"{_listening_text(settings)}"
            "Los endpoints, salvo /health, exigen un token Bearer."
        ),
    )
    app.state.token_validator = token_validator or AnyTokenValidator()
    clock = clock or SystemClock()
    key_states = key_states or InMemoryKeyStateRepository()
    screenshots = (
        PlaywrightScreenshotCapturer() if _uses_real_runner(settings, job_runner) else None
    )
    if audit_log is None and settings is not None:
        audit_log = MonthlyAuditLog(settings.logs_dir, clock, screenshot_capturer=screenshots)
    runner = job_runner or choose_job_runner(settings, allowlist, clock, key_states, screenshots)
    _register_job_use_cases(app, runner, job_scheduler, clock, audit_log, key_states)
    register_error_handlers(app)
    app.include_router(health.router)
    app.include_router(downloads.router)
    listing_max_bytes = settings.listing_max_bytes if settings else DEFAULT_LISTING_MAX_BYTES
    app.state.listing_max_bytes = listing_max_bytes
    app.add_middleware(ListingSizeLimitMiddleware, max_bytes=listing_max_bytes)
    if allowlist is not None:
        _apply_allowlist(app, allowlist)
    return app


def _uses_real_runner(settings: AppSettings | None, job_runner: JobRunner | None) -> bool:
    """Indica si los trabajos los ejecutará el ejecutor real elegido en la configuración."""
    return job_runner is None and settings is not None and settings.runner is RunnerKind.REAL


def choose_job_runner(
    settings: AppSettings | None,
    allowlist: Allowlist | None,
    clock: Clock,
    key_states: KeyStateRepository,
    screenshots: PlaywrightScreenshotCapturer | None,
) -> JobRunner:
    """Elige el ejecutor según la configuración: el real, o el simulado para probar la API.

    Raises:
        ValueError: Si se pide el ejecutor real sin lista blanca de dominios.
    """
    if settings is None or screenshots is None or settings.runner is not RunnerKind.REAL:
        return SimulatedJobRunner()
    if allowlist is None:
        raise ValueError("El ejecutor real necesita la lista blanca de dominios permitidos.")
    return build_real_job_runner(settings, allowlist, clock, key_states, screenshots)


def _register_job_use_cases(
    app: FastAPI,
    job_runner: JobRunner,
    job_scheduler: JobScheduler | None,
    clock: Clock,
    audit_log: AuditLog | None,
    key_states: KeyStateRepository,
) -> None:
    """Crea el registro de trabajos y los casos de uso que usan los endpoints de descargas."""
    repository = InMemoryJobRepository()
    scheduler = job_scheduler or BackgroundJobExecutor(
        RunDownloadJob(job_runner, clock, key_states, audit_log)
    )
    app.state.job_scheduler = scheduler
    app.state.create_download_job = CreateDownloadJob(repository, scheduler, clock)
    app.state.create_download_from_listing = CreateDownloadFromListing(repository, scheduler, clock)
    app.state.get_download_job = GetDownloadJob(repository, clock)
    app.state.cancel_download_job = CancelDownloadJob(repository, scheduler, clock)
    app.state.retry_missing_keys = RetryMissingKeys(repository, key_states, scheduler, clock)


@asynccontextmanager
async def _interrupt_jobs_on_shutdown(app: FastAPI) -> AsyncIterator[None]:
    """Al detener el servidor interrumpe el trabajo activo, conservando lo ya procesado."""
    yield
    scheduler: JobScheduler = app.state.job_scheduler
    scheduler.shutdown()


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
