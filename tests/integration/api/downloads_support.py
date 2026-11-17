"""Apoyo de las pruebas de descargas: aplicación con dobles y cuerpos de ejemplo."""

from collections.abc import Callable
from typing import Any

from fastapi import FastAPI
from fastapi.testclient import TestClient

from sri_descargas.application.ports.job_runner import JobRunner
from sri_descargas.application.ports.job_scheduler import JobScheduler
from sri_descargas.infrastructure.background_job_executor import BackgroundJobExecutor
from sri_descargas.interfaces.api.app import create_app
from tests.unit.job_fakes import FixedClock, RecordingScheduler, ScriptedRunner

PASSWORD = "Cl4ve-F1ctic1a"  # pragma: allowlist secret
AUTH = {"Authorization": "Bearer token-de-prueba"}
VALID_BODY: dict[str, Any] = {
    "identification": "1710034065001",
    "sri_password": PASSWORD,
    "date_from": "2026-01-01",
    "date_to": "2026-11-30",
    "voucher_types": ["01", "04", "07"],
    "download_mode": "PENDING",
}


def queued_client() -> tuple[TestClient, RecordingScheduler, FixedClock]:
    """Cliente cuyo programador no ejecuta: los trabajos se quedan en ``QUEUED``."""
    scheduler, clock = RecordingScheduler(), FixedClock()
    app = create_app(job_scheduler=scheduler, clock=clock)
    return TestClient(app), scheduler, clock


def running_client(
    script: Callable[..., None] | None = None,
) -> tuple[TestClient, FastAPI, FixedClock]:
    """Cliente con ejecución real en hilos y un ejecutor simulado con el guion indicado."""
    clock = FixedClock()
    runner: JobRunner = ScriptedRunner(script)
    app = create_app(job_runner=runner, clock=clock)
    return TestClient(app), app, clock


def wait_for_jobs(app: FastAPI) -> None:
    """Espera a que terminen los trabajos lanzados en segundo plano."""
    scheduler: JobScheduler = app.state.job_scheduler
    assert isinstance(scheduler, BackgroundJobExecutor)
    scheduler.wait(timeout=5)
