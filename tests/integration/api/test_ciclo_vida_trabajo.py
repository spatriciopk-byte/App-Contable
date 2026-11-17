"""Prueba de punta a punta del ciclo de vida de un trabajo por la API con el ejecutor simulado."""

import threading
from collections.abc import Callable

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.infrastructure.simulation.simulated_job_runner import SimulatedJobRunner
from sri_descargas.interfaces.api.app import create_app
from tests.unit.job_fakes import FixedClock, ScriptedRunner, summary

from .downloads_support import AUTH, VALID_BODY, wait_for_jobs

pytestmark = pytest.mark.integration

KEYS = 20
PAUSE_AFTER_KEYS = 8
PREPARATION_SLEEPS = 2


class PausingSleep:
    """Espera simulada que se detiene tras ``PAUSE_AFTER_KEYS`` claves hasta que se libere."""

    def __init__(self) -> None:
        """Prepara los eventos de pausa y de liberación."""
        self.paused = threading.Event()
        self.release = threading.Event()
        self._calls = 0

    def __call__(self, _seconds: float) -> None:
        self._calls += 1
        if self._calls == PREPARATION_SLEEPS + PAUSE_AFTER_KEYS:
            self.paused.set()
            assert self.release.wait(timeout=5)


def client_with(runner: object, clock: FixedClock | None = None) -> tuple[TestClient, FastAPI]:
    app = create_app(job_runner=runner, clock=clock or FixedClock())  # type: ignore[arg-type]
    return TestClient(app), app


def create(client: TestClient) -> str:
    response = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)
    assert response.status_code == 202
    return str(response.json()["job_id"])


def get(client: TestClient, job_id: str) -> dict[str, object]:
    response = client.get(f"/v1/downloads/{job_id}", headers=AUTH)
    assert response.status_code == 200
    body: dict[str, object] = response.json()
    return body


@pytest.mark.tc("US-002/TC-001", "US-002/TC-022", "US-002/TC-026", "US-002/TC-031", "US-002/TC-035")
def test_ciclo_completo_en_cola_en_curso_conflicto_y_completado() -> None:
    gate = PausingSleep()
    clock = FixedClock()
    client, app = client_with(SimulatedJobRunner(keys=KEYS, tick_seconds=0, sleep=gate), clock)

    job_id = create(client)
    assert gate.paused.wait(timeout=5)
    clock.advance(16)

    running = get(client, job_id)
    progress: dict[str, object] = running["progress"]  # type: ignore[assignment]
    assert running["status"] == "RUNNING"
    assert running["started_at"] is not None
    assert progress["step"] == "DOWNLOADING_XML"
    assert (progress["downloaded"], progress["total"], progress["remaining"]) == (8, KEYS, 12)
    assert (progress["percentage"], progress["elapsed_seconds"]) == (40, 16)
    assert progress["estimated_remaining_seconds"] == 24

    conflict = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)
    active = conflict.json()["error"]["details"]["active_job"]
    assert conflict.status_code == 409
    assert (active["job_id"], active["status"], active["percentage"]) == (job_id, "RUNNING", 40)
    assert active["identification"] == "17xxxxxxxx001"

    gate.release.set()
    wait_for_jobs(app)

    done = get(client, job_id)
    final_progress: dict[str, object] = done["progress"]  # type: ignore[assignment]
    assert (done["status"], done["outcome"]) == ("COMPLETED", "COMPLETED")
    assert (final_progress["step"], final_progress["percentage"]) == ("FINISHED", 100)
    assert final_progress["estimated_remaining_seconds"] == 0
    assert done["finished_at"] is not None
    assert done["summary"]["totals"]["downloaded"] == KEYS  # type: ignore[index]
    assert done["error"] is None
    assert client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).status_code == 202
    wait_for_jobs(app)


@pytest.mark.tc("US-002/TC-032")
def test_el_captcha_pasa_por_awaiting_captcha_y_el_trabajo_sigue_ocupando_el_turno() -> None:
    waiting, resume = threading.Event(), threading.Event()

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        reporter.awaiting_captcha()
        waiting.set()
        assert resume.wait(timeout=5)
        reporter.captcha_resolved()

    client, app = client_with(ScriptedRunner(script))
    job_id = create(client)
    assert waiting.wait(timeout=5)

    assert get(client, job_id)["status"] == "AWAITING_CAPTCHA"
    assert client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).status_code == 409
    resume.set()
    wait_for_jobs(app)

    assert get(client, job_id)["status"] == "COMPLETED"


@pytest.mark.tc("US-002/TC-036")
def test_un_ejecutor_que_deja_claves_faltantes_termina_completed_with_missing() -> None:
    client, app = client_with(ScriptedRunner(result=summary(missing=2)))
    job_id = create(client)
    wait_for_jobs(app)

    body = get(client, job_id)

    assert (body["status"], body["outcome"]) == ("COMPLETED", "COMPLETED_WITH_MISSING")
    assert body["summary"]["totals"]["missing"] == 2  # type: ignore[index]


def _failing(code: ErrorCode, message: str) -> Callable[[DownloadJob, ProgressReporter], None]:
    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        raise JobFailedError(code, message)

    return script


@pytest.mark.tc("US-002/TC-039")
@pytest.mark.parametrize(
    ("code", "message"),
    [
        (
            ErrorCode.SRI_CREDENTIALS_REJECTED,
            "El portal del SRI rechazó la identificación o la clave.",
        ),
        (ErrorCode.SRI_UNAVAILABLE, "El portal del SRI no está disponible."),
        (ErrorCode.STORAGE_ERROR, "No se pudo escribir en la carpeta de destino de los archivos."),
        (ErrorCode.INTERNAL_ERROR, "Ocurrió un error interno al ejecutar la descarga."),
    ],
)
def test_un_trabajo_fallido_informa_su_codigo_y_su_mensaje_y_libera_el_turno(
    code: ErrorCode, message: str
) -> None:
    client, app = client_with(ScriptedRunner(_failing(code, message)))
    job_id = create(client)
    wait_for_jobs(app)

    body = get(client, job_id)

    assert body["status"] == "FAILED"
    assert body["error"] == {"code": code.value, "message": message}
    assert body["outcome"] is None
    assert client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).status_code == 202
    wait_for_jobs(app)


@pytest.mark.tc("US-002/TC-039")
def test_un_error_inesperado_del_ejecutor_se_informa_como_internal_error() -> None:
    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        raise RuntimeError("detalle interno que no debe verse")

    client, app = client_with(ScriptedRunner(script))
    job_id = create(client)
    wait_for_jobs(app)

    body = get(client, job_id)

    assert body["status"] == "FAILED"
    assert body["error"]["code"] == "INTERNAL_ERROR"  # type: ignore[index]
    assert "detalle interno" not in str(body)


@pytest.mark.tc("US-002/TC-044")
def test_cambiar_el_ejecutor_no_modifica_los_endpoints_ni_el_ciclo_de_vida() -> None:
    results: list[str] = []
    for runner in (
        ScriptedRunner(),
        ScriptedRunner(
            _failing(ErrorCode.SRI_UNAVAILABLE, "El portal del SRI no está disponible.")
        ),
    ):
        client, app = client_with(runner)
        job_id = create(client)
        wait_for_jobs(app)
        results.append(str(get(client, job_id)["status"]))

    assert results == ["COMPLETED", "FAILED"]


@pytest.mark.tc("US-002/TC-062", "US-002/TC-063")
@pytest.mark.parametrize(
    ("sent", "received"),
    [
        ("PENDING", "PENDING"),
        ("FAILED_ONLY", "FAILED_ONLY"),
        ("ALL", "ALL"),
        (None, "PENDING"),
    ],
)
def test_el_puerto_de_ejecucion_recibe_el_modo_solicitado_o_pending_si_se_omite(
    sent: str | None, received: str
) -> None:
    modes: list[str] = []

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        modes.append(job.download_mode.value)

    client, app = client_with(ScriptedRunner(script))
    body = {**VALID_BODY, "download_mode": sent}
    response = client.post("/v1/downloads", json=body, headers=AUTH)
    wait_for_jobs(app)

    assert response.status_code == 202
    assert modes == [received]
