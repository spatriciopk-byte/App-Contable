"""Pruebas de integración de POST /v1/downloads/{job_id}/retry: 202, 404 y los 409."""

from datetime import date

import pytest
from fastapi.testclient import TestClient

from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_models import JobSummary, KeyTotals, NotDownloadedKey
from sri_descargas.interfaces.api.app import create_app
from tests.unit.job_fakes import BlockingRunner, FixedClock, ScriptedRunner

from .downloads_support import AUTH, PASSWORD, VALID_BODY, wait_for_jobs

pytestmark = pytest.mark.integration


def missing_summary(missing: int) -> JobSummary:
    keys = tuple(
        NotDownloadedKey(
            access_key=f"{number:049d}",
            voucher_type="01",
            issue_date=date(2026, 3, 1),
            status=KeyFinalStatus.MISSING,
            reason=None,
            sri_message=None,
            attempts=1,
        )
        for number in range(missing)
    )
    totals = KeyTotals(
        listed=10, invalid=0, valid=10, downloaded=10 - missing, not_authorized=0, missing=missing
    )
    return JobSummary(totals=totals, not_downloaded=keys, outputs=())


def finished_job(missing: int) -> tuple[TestClient, str]:
    app = create_app(job_runner=ScriptedRunner(result=missing_summary(missing)), clock=FixedClock())
    client = TestClient(app)
    job_id = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).json()["job_id"]
    wait_for_jobs(app)
    return client, str(job_id)


def test_reintentar_un_trabajo_con_faltantes_responde_202_con_un_trabajo_nuevo() -> None:
    client, job_id = finished_job(missing=3)

    response = client.post(f"/v1/downloads/{job_id}/retry", headers=AUTH)

    body = response.json()
    assert response.status_code == 202
    assert body["job_id"] != job_id
    assert body["status"] == "QUEUED"
    assert (body["effective_date_from"], body["effective_date_to"]) == ("2026-01-01", "2026-11-16")
    assert response.headers["Location"] == f"/v1/downloads/{body['job_id']}"
    assert PASSWORD not in response.text


def test_el_trabajo_de_reintento_es_retry_y_apunta_al_original() -> None:
    client, job_id = finished_job(missing=3)

    new_id = client.post(f"/v1/downloads/{job_id}/retry", headers=AUTH).json()["job_id"]

    job = client.get(f"/v1/downloads/{new_id}", headers=AUTH).json()
    assert (job["kind"], job["retry_of"], job["download_mode"]) == (
        "RETRY",
        job_id,
        "FAILED_ONLY",
    )


def test_el_reintento_de_un_trabajo_sin_faltantes_responde_409_job_not_retryable() -> None:
    client, job_id = finished_job(missing=0)

    response = client.post(f"/v1/downloads/{job_id}/retry", headers=AUTH)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "JOB_NOT_RETRYABLE"


def test_reintentar_con_un_trabajo_en_curso_responde_409_job_in_progress_con_su_avance() -> None:
    runner = BlockingRunner()
    app = create_app(job_runner=runner, clock=FixedClock())
    client = TestClient(app)
    job_id = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).json()["job_id"]
    assert runner.started.wait(timeout=5)

    response = client.post(f"/v1/downloads/{job_id}/retry", headers=AUTH)

    error = response.json()["error"]
    assert response.status_code == 409
    assert error["code"] == "JOB_IN_PROGRESS"
    assert error["details"]["active_job"]["job_id"] == job_id
    client.delete(f"/v1/downloads/{job_id}", headers=AUTH)


def test_reintentar_un_trabajo_inexistente_responde_404_job_not_found() -> None:
    client, _ = finished_job(missing=1)

    response = client.post("/v1/downloads/no-existe/retry", headers=AUTH)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "JOB_NOT_FOUND"


def test_reintentar_exige_token_bearer() -> None:
    client, job_id = finished_job(missing=1)

    response = client.post(f"/v1/downloads/{job_id}/retry")

    assert response.status_code == 401
