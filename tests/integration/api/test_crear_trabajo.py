"""Pruebas de integración de POST /v1/downloads: 202, errores 422, 409 con avance y la clave."""

from typing import Any

import pytest

from .downloads_support import (
    AUTH,
    PASSWORD,
    VALID_BODY,
    queued_client,
    running_client,
    wait_for_jobs,
)

pytestmark = pytest.mark.integration

JOB_ID_LENGTH = 36


@pytest.mark.tc("US-002/TC-001")
def test_un_cuerpo_valido_responde_202_con_el_trabajo_en_queued_y_location() -> None:
    client, scheduler, _ = queued_client()

    response = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)

    body = response.json()
    assert response.status_code == 202
    assert set(body) == {"job_id", "status", "effective_date_from", "effective_date_to"}
    assert len(body["job_id"]) == JOB_ID_LENGTH
    assert body["status"] == "QUEUED"
    assert response.headers["Location"] == f"/v1/downloads/{body['job_id']}"
    assert len(scheduler.scheduled) == 1


@pytest.mark.tc("US-002/TC-050")
def test_el_date_to_del_mes_actual_se_recorta_a_hoy_en_la_respuesta() -> None:
    client, _, _ = queued_client()

    body = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).json()

    assert (body["effective_date_from"], body["effective_date_to"]) == ("2026-01-01", "2026-11-16")


@pytest.mark.tc("US-002/TC-002")
def test_un_solo_dia_se_acepta() -> None:
    client, _, _ = queued_client()
    payload = {**VALID_BODY, "date_from": "2026-03-10", "date_to": "2026-03-10"}

    body = client.post("/v1/downloads", json=payload, headers=AUTH).json()

    assert (body["effective_date_from"], body["effective_date_to"]) == ("2026-03-10", "2026-03-10")


@pytest.mark.tc(
    "US-002/TC-003",
    "US-002/TC-005",
    "US-002/TC-008",
    "US-002/TC-009",
    "US-002/TC-011",
    "US-002/TC-013",
    "US-002/TC-052",
    "US-002/TC-059",
)
@pytest.mark.parametrize(
    "override",
    [
        {"identification": "17100340A5"},
        {"identification": "171003406"},
        {"identification": "1710034066"},
        {"identification": "1710034065002"},
        {"date_from": "2026/03/01"},
        {"date_from": "2026-02-30"},
        {"date_from": "2026-11-17", "date_to": "2026-11-30"},
        {"date_from": "2026-02-01", "date_to": "2026-01-31"},
        {"date_from": "2025-11-15", "date_to": "2026-11-14"},
        {"date_from": "2026-10-01", "date_to": "2026-12-31"},
        {"voucher_types": []},
        {"voucher_types": ["01", "01"]},
        {"voucher_types": ["01", "99"]},
        {"download_mode": "NONE"},
        {"download_mode": "pending"},
    ],
)
def test_una_solicitud_invalida_responde_422_sin_crear_trabajo(override: dict[str, Any]) -> None:
    client, scheduler, _ = queued_client()

    response = client.post("/v1/downloads", json={**VALID_BODY, **override}, headers=AUTH)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_PARAMETERS"
    assert scheduler.scheduled == []
    assert PASSWORD not in response.text


@pytest.mark.tc("US-002/TC-019")
def test_un_cuerpo_sin_voucher_types_responde_422_y_no_asume_todos() -> None:
    client, scheduler, _ = queued_client()
    payload = {k: v for k, v in VALID_BODY.items() if k != "voucher_types"}

    response = client.post("/v1/downloads", json=payload, headers=AUTH)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_PARAMETERS"
    assert scheduler.scheduled == []


@pytest.mark.tc("US-002/TC-049")
@pytest.mark.parametrize("extra", [{"output_dir": "C:\\temp"}, {"logs_dir": "x"}, {"otro": 1}])
def test_un_campo_desconocido_como_output_dir_responde_422(extra: dict[str, Any]) -> None:
    client, scheduler, _ = queued_client()

    response = client.post("/v1/downloads", json={**VALID_BODY, **extra}, headers=AUTH)

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_PARAMETERS"
    assert scheduler.scheduled == []


def test_un_json_mal_formado_responde_422() -> None:
    client, _, _ = queued_client()

    response = client.post(
        "/v1/downloads", content="{no es json", headers={**AUTH, "Content-Type": "application/json"}
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "INVALID_PARAMETERS"


@pytest.mark.tc("US-002/TC-022", "US-002/TC-023")
def test_con_un_trabajo_activo_responde_409_con_su_avance_y_el_ruc_oculto() -> None:
    client, scheduler, clock = queued_client()
    first = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH).json()
    job = scheduler.scheduled[0]
    job.start(clock.now())
    clock.advance(214)

    response = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)

    error = response.json()["error"]
    active = error["details"]["active_job"]
    assert response.status_code == 409
    assert error["code"] == "JOB_IN_PROGRESS"
    assert "17xxxxxxxx001" in error["message"]
    assert set(active) == {
        "job_id", "status", "step", "current_month", "current_day", "downloaded", "total",
        "remaining", "percentage", "started_at", "elapsed_seconds", "estimated_remaining_seconds",
        "date_from", "date_to", "voucher_types", "identification",
    }  # fmt: skip
    assert active["job_id"] == first["job_id"]
    assert active["status"] == "RUNNING"
    assert active["elapsed_seconds"] == 214
    assert active["identification"] == "17xxxxxxxx001"
    assert active["voucher_types"] == ["01", "04", "07"]
    assert len(scheduler.scheduled) == 1


@pytest.mark.tc("US-002/TC-024")
def test_un_trabajo_en_cola_tambien_responde_409() -> None:
    client, _, _ = queued_client()
    client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)

    response = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)

    assert response.status_code == 409
    assert response.json()["error"]["details"]["active_job"]["status"] == "QUEUED"
    assert response.json()["error"]["details"]["active_job"]["started_at"] is None


@pytest.mark.tc("US-002/TC-025")
def test_un_trabajo_terminado_libera_el_turno() -> None:
    client, app, _ = running_client()
    first = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)
    wait_for_jobs(app)

    second = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)

    assert (first.status_code, second.status_code) == (202, 202)
    assert first.json()["job_id"] != second.json()["job_id"]
    wait_for_jobs(app)


@pytest.mark.tc("US-002/TC-041")
def test_la_clave_no_aparece_en_ninguna_respuesta() -> None:
    client, scheduler, clock = queued_client()
    post = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)
    job_id = post.json()["job_id"]
    scheduler.scheduled[0].start(clock.now())
    get = client.get(f"/v1/downloads/{job_id}", headers=AUTH)
    conflict = client.post("/v1/downloads", json=VALID_BODY, headers=AUTH)

    for response in (post, get, conflict):
        assert PASSWORD not in response.text
        assert "1710034065001" not in response.text


def test_sin_token_responde_401() -> None:
    client, scheduler, _ = queued_client()

    response = client.post("/v1/downloads", json=VALID_BODY)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "TOKEN_MISSING"
    assert scheduler.scheduled == []
