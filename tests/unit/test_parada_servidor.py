"""Pruebas unitarias de la parada del servidor: el trabajo activo se interrumpe y se registra."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from sri_descargas.application.use_cases.run_download_job import RunDownloadJob
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.enums.run_result_enum import RunResult
from sri_descargas.domain.enums.runner_kind_enum import RunnerKind
from sri_descargas.infrastructure.background_job_executor import BackgroundJobExecutor
from sri_descargas.infrastructure.config.app_settings import AppSettings
from sri_descargas.interfaces.api.app import create_app
from tests.integration.api.downloads_support import AUTH, VALID_BODY
from tests.unit.job_fakes import BlockingRunner, FixedClock, RecordingAuditLog, summary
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


def test_shutdown_registra_el_fin_como_interrumpido() -> None:
    audit = RecordingAuditLog()
    runner = BlockingRunner()
    executor = BackgroundJobExecutor(RunDownloadJob(runner, FixedClock(), audit_log=audit))
    executor.schedule(make_job())
    assert runner.started.wait(timeout=5)

    executor.shutdown()

    assert audit.finished == [("a3f9c2d1", RunResult.INTERRUPTED, None)]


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


def test_al_detener_la_aplicacion_la_bitacora_mensual_queda_con_el_fin_interrumpido(
    tmp_path: Path,
) -> None:
    runner = BlockingRunner()
    settings = AppSettings(
        host="127.0.0.1",
        port=8765,
        allowlist_file=tmp_path / "allowlist.toml",
        output_dir=tmp_path / "salida",
        logs_dir=tmp_path / "logs",
        profiles_dir=Path("perfiles"),
        runner=RunnerKind.SIMULATED,
        listing_max_bytes=5_242_880,
    )
    app = create_app(job_runner=runner, clock=FixedClock(), settings=settings)

    with TestClient(app) as client:
        client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)
        assert runner.started.wait(timeout=5)

    jsonl = (tmp_path / "logs" / "2026-11" / "bitacora_2026-11.jsonl").read_text(encoding="utf-8")
    events = [json.loads(line) for line in jsonl.splitlines()]
    assert [e["status"] for e in events] == ["INICIO", "FIN"]
    assert events[-1]["result"] == "INTERRUMPIDO"
    assert VALID_BODY["sri_password"] not in jsonl
