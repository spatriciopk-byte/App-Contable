"""Pruebas unitarias de la parada del servidor: el trabajo activo se interrumpe y se registra."""

import logging

import pytest
from fastapi.testclient import TestClient

from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.infrastructure.background_job_executor import BackgroundJobExecutor
from sri_descargas.interfaces.api.app import create_app
from tests.integration.api.downloads_support import AUTH, VALID_BODY
from tests.unit.job_fakes import BlockingRunner, FixedClock, summary
from tests.unit.test_download_job import make_job


def test_shutdown_interrumpe_el_trabajo_activo_y_conserva_lo_procesado() -> None:
    runner = BlockingRunner(summary(missing=4))
    executor = BackgroundJobExecutor(RunDownloadJob(runner, FixedClock()))
    job = make_job()
    executor.schedule(job)
    assert runner.started.wait(timeout=5)

    executor.shutdown()

    assert job.status is JobStatus.CANCELLED
    assert job.summary is not None
    assert job.summary.totals.downloaded == 6
    assert job.password is None


def test_shutdown_registra_el_fin_como_interrumpido(caplog: pytest.LogCaptureFixture) -> None:
    runner = BlockingRunner()
    executor = BackgroundJobExecutor(RunDownloadJob(runner, FixedClock()))
    job = make_job()
    executor.schedule(job)
    assert runner.started.wait(timeout=5)

    with caplog.at_level(logging.INFO):
        executor.shutdown()

    assert any("INTERRUMPIDO" in message and job.job_id in message for message in caplog.messages)


def test_shutdown_sin_trabajos_activos_no_hace_nada() -> None:
    BackgroundJobExecutor(RunDownloadJob(BlockingRunner(), FixedClock())).shutdown()


def test_al_detener_la_aplicacion_el_trabajo_activo_queda_cancelled() -> None:
    runner = BlockingRunner(summary(missing=2))
    app = create_app(job_runner=runner, clock=FixedClock())

    with TestClient(app) as client:
        created = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)
        assert created.status_code == 202
        job_id = created.json()["job_id"]
        assert runner.started.wait(timeout=5)

    snapshot = app.state.get_download_job.execute(job_id)
    assert snapshot.job.status is JobStatus.CANCELLED
