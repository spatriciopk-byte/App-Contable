"""Pruebas de integración de GET /v1/downloads/{job_id}: estado, progreso, resumen y errores."""

import threading
from dataclasses import replace
from typing import Any

import pytest

from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import Progress
from tests.unit.job_fakes import PASSWORD as UNIT_PASSWORD

from .downloads_support import (
    AUTH,
    PASSWORD,
    VALID_BODY,
    queued_client,
    running_client,
    wait_for_jobs,
)

pytestmark = pytest.mark.integration

JOB_FIELDS = {
    "job_id", "kind", "retry_of", "status", "outcome", "date_from", "date_to",
    "effective_date_from", "effective_date_to", "voucher_types", "download_mode", "created_at",
    "started_at", "finished_at", "progress", "summary", "error",
}  # fmt: skip
PROGRESS_FIELDS = {
    "step", "message", "current_month", "current_day", "downloaded", "total", "remaining",
    "percentage", "elapsed_seconds", "estimated_remaining_seconds",
}  # fmt: skip


def create(client) -> str:  # type: ignore[no-untyped-def]
    return str(client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).json()["job_id"])


def get(client, job_id: str) -> dict[str, Any]:  # type: ignore[no-untyped-def]
    response = client.get(f"/v1/downloads/{job_id}", headers=AUTH)
    assert response.status_code == 200
    body: dict[str, Any] = response.json()
    return body


@pytest.mark.tc("US-002/TC-018", "US-002/TC-026", "US-002/TC-027", "US-002/TC-038")
def test_un_trabajo_en_cola_informa_estado_rango_y_progreso_inicial() -> None:
    client, _, _ = queued_client()
    job_id = create(client)

    response = client.get(f"/v1/downloads/{job_id}", headers=AUTH)

    body = response.json()
    assert response.status_code == 200
    assert set(body) == JOB_FIELDS
    assert set(body["progress"]) == PROGRESS_FIELDS
    assert (body["job_id"], body["kind"], body["status"]) == (job_id, "DOWNLOAD", "QUEUED")
    assert (body["effective_date_from"], body["effective_date_to"]) == ("2026-01-01", "2026-11-16")
    assert (body["date_from"], body["date_to"]) == ("2026-01-01", "2026-11-30")
    assert body["voucher_types"] == ["01", "04", "07"]
    assert body["download_mode"] == "PENDING"
    assert (body["started_at"], body["finished_at"], body["outcome"]) == (None, None, None)
    assert (body["summary"], body["error"], body["retry_of"]) == (None, None, None)
    progress = body["progress"]
    assert (progress["step"], progress["percentage"], progress["elapsed_seconds"]) == (
        "WAITING",
        0,
        None,
    )


@pytest.mark.tc("US-002/TC-026")
def test_un_trabajo_en_curso_informa_progreso_tiempos_y_estimacion() -> None:
    entered, release = threading.Event(), threading.Event()

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        base = Progress.initial().with_step(
            ProgressStep.DOWNLOADING_XML, "Descargando XML de 2026-03"
        )
        reporter.report(
            replace(
                base,
                current_month="2026-03",
                current_day=job.effective_date_from,
                downloaded=40,
                total=100,
                remaining=60,
            )
        )
        entered.set()
        assert release.wait(timeout=5)

    client, app, clock = running_client(script)
    job_id = create(client)
    assert entered.wait(timeout=5)
    clock.advance(40)

    body = client.get(f"/v1/downloads/{job_id}", headers=AUTH).json()

    progress = body["progress"]
    assert body["status"] == "RUNNING"
    assert body["started_at"] is not None
    assert (progress["step"], progress["message"]) == (
        "DOWNLOADING_XML",
        "Descargando XML de 2026-03",
    )
    assert (progress["current_month"], progress["current_day"]) == ("2026-03", "2026-01-01")
    assert (progress["downloaded"], progress["total"], progress["remaining"]) == (40, 100, 60)
    assert (progress["percentage"], progress["elapsed_seconds"]) == (40, 40)
    assert progress["estimated_remaining_seconds"] == 60
    release.set()
    wait_for_jobs(app)


@pytest.mark.tc("US-002/TC-035")
def test_un_trabajo_completado_informa_outcome_y_resumen() -> None:
    client, app, _ = running_client()
    job_id = create(client)
    wait_for_jobs(app)

    body = client.get(f"/v1/downloads/{job_id}", headers=AUTH).json()

    assert (body["status"], body["outcome"]) == ("COMPLETED", "COMPLETED")
    assert body["finished_at"] is not None
    assert body["progress"]["step"] == "FINISHED"
    assert body["progress"]["percentage"] == 100
    assert set(body["summary"]) == {"totals", "not_downloaded", "outputs"}
    assert body["summary"]["totals"]["listed"] == 10
    assert body["error"] is None


@pytest.mark.tc("US-002/TC-039")
def test_un_trabajo_fallido_informa_codigo_y_mensaje_en_espanol() -> None:
    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        raise JobFailedError(ErrorCode.SRI_UNAVAILABLE, "El portal del SRI no está disponible.")

    client, app, _ = running_client(script)
    job_id = create(client)
    wait_for_jobs(app)

    response = client.get(f"/v1/downloads/{job_id}", headers=AUTH)

    body = response.json()
    assert response.status_code == 200
    assert body["status"] == "FAILED"
    assert body["error"] == {
        "code": "SRI_UNAVAILABLE",
        "message": "El portal del SRI no está disponible.",
    }
    assert body["outcome"] is None
    assert body["summary"] is not None
    assert PASSWORD not in response.text
    assert UNIT_PASSWORD not in response.text


@pytest.mark.tc("US-002/TC-029")
def test_un_job_id_inexistente_responde_404_job_not_found() -> None:
    client, _, _ = queued_client()

    response = client.get("/v1/downloads/3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34", headers=AUTH)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "JOB_NOT_FOUND"


@pytest.mark.tc("US-002/TC-030")
@pytest.mark.parametrize("job_id", ["abc", "123"])
def test_un_job_id_que_no_es_uuid_responde_404_job_not_found(job_id: str) -> None:
    client, _, _ = queued_client()

    response = client.get(f"/v1/downloads/{job_id}", headers=AUTH)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "JOB_NOT_FOUND"


def test_sin_token_responde_401() -> None:
    client, _, _ = queued_client()

    response = client.get("/v1/downloads/3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "TOKEN_MISSING"


def test_openapi_documenta_los_dos_endpoints_con_modelos_y_errores() -> None:
    client, _, _ = queued_client()

    paths = client.get("/openapi.json").json()["paths"]

    post, get = paths["/v1/downloads"]["post"], paths["/v1/downloads/{job_id}"]["get"]
    assert post["summary"] and post["description"] and get["summary"] and get["description"]
    assert set(post["responses"]) >= {"202", "401", "409", "422"}
    assert set(get["responses"]) >= {"200", "401", "404"}


@pytest.mark.tc("US-002/TC-028")
@pytest.mark.parametrize(("downloaded", "has_estimate"), [(4, False), (5, True)])
def test_la_estimacion_es_nula_hasta_cinco_claves_procesadas(
    downloaded: int, has_estimate: bool
) -> None:
    entered, release = threading.Event(), threading.Event()

    def script(job: DownloadJob, reporter: ProgressReporter) -> None:
        base = Progress.initial().with_step(ProgressStep.DOWNLOADING_XML, "Descargando XML")
        reporter.report(replace(base, downloaded=downloaded, total=100, remaining=100 - downloaded))
        entered.set()
        assert release.wait(timeout=5)

    client, app, clock = running_client(script)
    job_id = create(client)
    assert entered.wait(timeout=5)
    clock.advance(10)

    estimate = get(client, job_id)["progress"]["estimated_remaining_seconds"]

    assert (estimate is not None) is has_estimate
    release.set()
    wait_for_jobs(app)


@pytest.mark.tc("US-002/TC-057", "US-002/TC-058", "US-002/TC-061")
@pytest.mark.parametrize(
    ("sent", "reported"),
    [(None, "PENDING"), ("PENDING", "PENDING"), ("FAILED_ONLY", "FAILED_ONLY"), ("ALL", "ALL")],
)
def test_el_trabajo_informa_el_modo_de_descarga_usado(sent: str | None, reported: str) -> None:
    client, _, _ = queued_client()
    body = {**VALID_BODY, "download_mode": sent}
    job_id = client.post("/v1/downloads", json=body, headers=AUTH).json()["job_id"]

    assert get(client, job_id)["download_mode"] == reported
