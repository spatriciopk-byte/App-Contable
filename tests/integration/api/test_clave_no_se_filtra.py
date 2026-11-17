"""Prueba de que la clave del SRI no aparece en respuestas, logs ni archivos del trabajo."""

import logging
import threading
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.interfaces.api.app import create_app
from tests.unit.job_fakes import FixedClock, ScriptedRunner

from .downloads_support import AUTH, PASSWORD, VALID_BODY, wait_for_jobs

pytestmark = pytest.mark.integration

FULL_IDENTIFICATION = str(VALID_BODY["identification"])


def _all_responses(client: TestClient, job_id: str) -> list[str]:
    """Consulta el trabajo y provoca un 409 y un 422 para reunir todas las respuestas posibles."""
    conflict = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)
    invalid = client.post("/v1/downloads", json={**VALID_BODY, "voucher_types": []}, headers=AUTH)
    get = client.get(f"/v1/downloads/{job_id}", headers=AUTH)
    return [conflict.text, invalid.text, get.text]


@pytest.mark.tc("US-002/TC-041", "US-002/TC-042")
def test_la_clave_no_aparece_en_respuestas_logs_ni_archivos_con_un_trabajo_exitoso(
    caplog: pytest.LogCaptureFixture, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    caplog.set_level(logging.DEBUG)
    entered, release = threading.Event(), threading.Event()

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        entered.set()
        assert release.wait(timeout=5)

    app = create_app(job_runner=ScriptedRunner(script), clock=FixedClock())
    client = TestClient(app)
    post = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)
    assert entered.wait(timeout=5)

    responses = [post.text, *_all_responses(client, post.json()["job_id"])]
    release.set()
    wait_for_jobs(app)
    responses.append(client.get(f"/v1/downloads/{post.json()['job_id']}", headers=AUTH).text)

    for text in [*responses, caplog.text]:
        assert PASSWORD not in text
    assert all(FULL_IDENTIFICATION not in text for text in [*responses, caplog.text])
    assert list(tmp_path.iterdir()) == []


@pytest.mark.tc("US-002/TC-041", "US-002/TC-043")
def test_la_clave_no_aparece_si_el_ejecutor_falla_con_un_mensaje_que_la_contiene(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        raise RuntimeError(f"no se pudo iniciar sesión con la clave {PASSWORD}")

    app = create_app(job_runner=ScriptedRunner(script), clock=FixedClock())
    client = TestClient(app)
    job_id = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).json()["job_id"]
    wait_for_jobs(app)

    final = client.get(f"/v1/downloads/{job_id}", headers=AUTH)

    assert final.json()["status"] == "FAILED"
    assert PASSWORD not in final.text
    assert PASSWORD not in caplog.text
    assert FULL_IDENTIFICATION not in caplog.text


@pytest.mark.tc("US-002/TC-041")
def test_una_solicitud_rechazada_tampoco_devuelve_ni_registra_la_clave(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)
    client = TestClient(create_app(clock=FixedClock()))

    response = client.post(
        "/v1/downloads", json={**VALID_BODY, "identification": "1710034066"}, headers=AUTH
    )

    assert response.status_code == 422
    assert PASSWORD not in response.text
    assert PASSWORD not in caplog.text
