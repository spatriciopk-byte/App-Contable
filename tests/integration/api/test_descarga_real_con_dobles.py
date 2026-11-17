"""Integración de la API con el ejecutor real y dobles: crear, consultar, cancelar y reintentar."""

import threading
from pathlib import Path
from threading import Event

import pytest
from fastapi.testclient import TestClient

from sri_descargas.domain.authorization_errors import RetriesExhaustedError
from sri_descargas.domain.authorization_response import CountedAuthorization
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.interfaces.api.app import create_app
from tests.unit.job_fakes import FixedClock
from tests.unit.real_runner_support import AUTHORIZED, NOT_AUTHORIZED, Harness, march_key

from .downloads_support import AUTH, PASSWORD, VALID_BODY, wait_for_jobs

pytestmark = pytest.mark.integration

_K1, _K2, _K3 = march_key(5, 1), march_key(10, 2), march_key(20, 3)


def _client(harness: Harness) -> tuple[TestClient, object]:
    app = create_app(job_runner=harness.runner, key_states=harness.key_states, clock=FixedClock())
    return TestClient(app), app


def _post(client: TestClient) -> str:
    response = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)
    assert response.status_code == 202
    return str(response.json()["job_id"])


def test_a_download_runs_end_to_end_and_the_job_reports_the_reconciliation(
    tmp_path: Path,
) -> None:
    harness = Harness(
        tmp_path,
        [_K1, _K2, _K3],
        responses={_K2: NOT_AUTHORIZED, _K3: RetriesExhaustedError(7, "sin respuesta")},
    )
    client, app = _client(harness)

    job_id = _post(client)
    wait_for_jobs(app)  # type: ignore[arg-type]

    response = client.get(f"/v1/downloads/{job_id}", headers=AUTH)
    body = response.json()
    assert (body["status"], body["outcome"]) == ("COMPLETED", "COMPLETED_WITH_MISSING")
    totals = body["summary"]["totals"]
    assert (totals["valid"], totals["downloaded"]) == (3, 1)
    assert (totals["not_authorized"], totals["missing"]) == (1, 1)
    not_downloaded = {item["access_key"]: item for item in body["summary"]["not_downloaded"]}
    assert not_downloaded[_K2]["status"] == "NOT_AUTHORIZED"
    assert not_downloaded[_K3]["reason"] == "RETRIES_EXHAUSTED"
    assert body["summary"]["outputs"][0]["month"] == "2026-03"
    assert PASSWORD not in response.text
    assert harness.session.credentials[0].password == PASSWORD


def test_the_retry_only_queries_the_missing_keys_without_the_portal_or_the_sri_password(
    tmp_path: Path,
) -> None:
    harness = Harness(
        tmp_path, [_K1, _K2], responses={_K2: RetriesExhaustedError(7, "sin respuesta")}
    )
    client, app = _client(harness)
    job_id = _post(client)
    wait_for_jobs(app)  # type: ignore[arg-type]
    harness.authorization.responses.pop(_K2)
    harness.authorization.calls.clear()

    retry = client.post(f"/v1/downloads/{job_id}/retry", headers=AUTH)
    wait_for_jobs(app)  # type: ignore[arg-type]

    assert retry.status_code == 202
    retry_job = client.get(f"/v1/downloads/{retry.json()['job_id']}", headers=AUTH).json()
    assert (retry_job["kind"], retry_job["status"], retry_job["outcome"]) == (
        "RETRY",
        "COMPLETED",
        "COMPLETED",
    )
    assert retry_job["summary"]["totals"]["downloaded"] == 1
    assert harness.authorization.calls == [_K2]
    assert len(harness.session.credentials) == 1
    assert PASSWORD not in retry.text


def test_a_running_job_can_be_cancelled_and_keeps_what_it_downloaded(tmp_path: Path) -> None:
    gate = Event()

    class BlockingFirstKey:
        """Consulta que espera en la primera clave hasta que la prueba la libera."""

        def __init__(self) -> None:
            self.started = Event()
            self.calls: list[str] = []

        def authorize_counted(self, access_key: str) -> CountedAuthorization:
            self.calls.append(access_key)
            self.started.set()
            gate.wait(timeout=5)
            return CountedAuthorization(AUTHORIZED, 1)

    blocking = BlockingFirstKey()
    harness = Harness(tmp_path, [_K1, _K2, _K3], authorization=blocking)
    client, _ = _client(harness)
    job_id = _post(client)
    assert blocking.started.wait(timeout=5)

    second = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)
    threading.Timer(0.1, gate.set).start()
    cancelled = client.delete(f"/v1/downloads/{job_id}", headers=AUTH)

    assert second.status_code == 409
    assert cancelled.status_code == 200
    body = cancelled.json()
    assert body["status"] == "CANCELLED"
    assert body["summary"]["totals"]["downloaded"] == 1
    assert len(blocking.calls) == 1
    assert PASSWORD not in cancelled.text


def test_a_rejected_login_ends_the_job_as_failed_with_its_code(tmp_path: Path) -> None:
    error = JobFailedError(ErrorCode.SRI_CREDENTIALS_REJECTED, "El SRI rechazó la clave.")
    harness = Harness(tmp_path, [_K1], session_error=error)
    client, app = _client(harness)

    job_id = _post(client)
    wait_for_jobs(app)  # type: ignore[arg-type]

    response = client.get(f"/v1/downloads/{job_id}", headers=AUTH)
    body = response.json()
    assert body["status"] == "FAILED"
    assert body["error"]["code"] == "SRI_CREDENTIALS_REJECTED"
    assert harness.authorization.calls == []
    assert PASSWORD not in response.text
