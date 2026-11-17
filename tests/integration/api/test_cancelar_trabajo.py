"""Pruebas de integración de DELETE /v1/downloads/{job_id}: 200, 409 y 404."""

import pytest
from fastapi.testclient import TestClient

from sri_descargas.interfaces.api.app import create_app
from tests.unit.job_fakes import BlockingRunner, FixedClock, ScriptedRunner, summary

from .downloads_support import AUTH, PASSWORD, VALID_BODY, queued_client, wait_for_jobs

pytestmark = pytest.mark.integration


def test_cancelar_un_trabajo_en_curso_responde_200_con_cancelled_y_conserva_lo_procesado() -> None:
    runner = BlockingRunner(summary(missing=7))
    app = create_app(job_runner=runner, clock=FixedClock())
    client = TestClient(app)
    job_id = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).json()["job_id"]
    assert runner.started.wait(timeout=5)

    response = client.delete(f"/v1/downloads/{job_id}", headers=AUTH)

    body = response.json()
    assert response.status_code == 200
    assert body["status"] == "CANCELLED"
    assert body["summary"]["totals"]["downloaded"] == 3
    assert PASSWORD not in response.text
    assert client.get(f"/v1/downloads/{job_id}", headers=AUTH).json()["status"] == "CANCELLED"


def test_cancelar_un_trabajo_en_cola_responde_200() -> None:
    client, _, _ = queued_client()
    job_id = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).json()["job_id"]

    response = client.delete(f"/v1/downloads/{job_id}", headers=AUTH)

    assert (response.status_code, response.json()["status"]) == (200, "CANCELLED")


def test_cancelar_un_trabajo_terminado_responde_409_job_already_finished() -> None:
    app = create_app(job_runner=ScriptedRunner(), clock=FixedClock())
    client = TestClient(app)
    job_id = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).json()["job_id"]
    wait_for_jobs(app)

    response = client.delete(f"/v1/downloads/{job_id}", headers=AUTH)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "JOB_ALREADY_FINISHED"


def test_cancelar_un_trabajo_inexistente_responde_404_job_not_found() -> None:
    client, _, _ = queued_client()

    response = client.delete("/v1/downloads/no-existe", headers=AUTH)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "JOB_NOT_FOUND"


def test_cancelar_exige_token_bearer() -> None:
    client, _, _ = queued_client()

    response = client.delete("/v1/downloads/cualquiera")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "TOKEN_MISSING"
