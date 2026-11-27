"""Pruebas de integración de POST /v1/downloads/from-listing: 202, 401, 409, 413 y errores 422."""

from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.runner_kind_enum import RunnerKind
from sri_descargas.infrastructure.config.app_settings import AppSettings
from sri_descargas.interfaces.api.app import create_app
from tests.unit.access_key_support import make_access_key
from tests.unit.job_fakes import FixedClock, RecordingScheduler
from tests.unit.listing_support import COLUMNS, build_listing, build_row

from .downloads_support import AUTH, PASSWORD, queued_client

pytestmark = pytest.mark.integration

URL = "/v1/downloads/from-listing"
RECIPIENT = "1710034065"
FEBRUARY = make_access_key(date(2026, 2, 3), "01", 1)
MARCH = make_access_key(date(2026, 3, 28), "04", 2)
JOB_ID_LENGTH = 36


def _listing(*keys: str, recipient: str = RECIPIENT) -> bytes:
    return build_listing([build_row(key, recipient=recipient) for key in keys])


def _upload(
    client: TestClient,
    content: bytes,
    data: dict[str, str] | None = None,
    headers: dict[str, str] | None = None,
):  # noqa: ANN202
    files = {"file": ("listado-recibidos.txt", content, "text/plain")}
    return client.post(
        URL, files=files, data=data or {}, headers=AUTH if headers is None else headers
    )


def _client_with_limit(tmp_path: Path, limit: int) -> tuple[TestClient, RecordingScheduler]:
    settings = AppSettings(
        host="localhost",
        port=9100,
        allowlist_file=tmp_path / "lista.toml",
        output_dir=tmp_path / "salida",
        logs_dir=tmp_path / "bitacora",
        profiles_dir=tmp_path / "perfiles",
        runner=RunnerKind.SIMULATED,
        listing_max_bytes=limit,
    )
    scheduler = RecordingScheduler()
    app = create_app(settings=settings, job_scheduler=scheduler, clock=FixedClock())
    return TestClient(app), scheduler


@pytest.mark.tc("US-015/TC-001")
def test_a_valid_listing_responds_202_with_the_job_in_queued_and_location() -> None:
    client, scheduler, _ = queued_client()

    response = _upload(client, _listing(FEBRUARY, MARCH))

    body = response.json()
    assert response.status_code == 202
    assert set(body) == {"job_id", "status", "effective_date_from", "effective_date_to"}
    assert len(body["job_id"]) == JOB_ID_LENGTH
    assert body["status"] == "QUEUED"
    assert (body["effective_date_from"], body["effective_date_to"]) == ("2026-02-03", "2026-03-28")
    assert response.headers["Location"] == f"/v1/downloads/{body['job_id']}"
    assert [job.kind for job in scheduler.scheduled] == [JobKind.LISTING]


@pytest.mark.tc("US-015/TC-003")
def test_the_created_job_can_be_queried_as_a_listing_job() -> None:
    client, _, _ = queued_client()
    job_id = _upload(client, _listing(FEBRUARY, MARCH), {"download_mode": "ALL"}).json()["job_id"]

    job = client.get(f"/v1/downloads/{job_id}", headers=AUTH).json()

    assert (job["kind"], job["download_mode"], job["voucher_types"]) == (
        "LISTING",
        "ALL",
        ["01", "04"],
    )
    assert (job["status"], job["retry_of"]) == ("QUEUED", None)


def test_the_response_never_repeats_the_identification_or_the_content() -> None:
    client, _, _ = queued_client()

    response = _upload(client, _listing(FEBRUARY))

    assert RECIPIENT not in response.text
    assert FEBRUARY not in response.text


@pytest.mark.tc("US-015/TC-002")
def test_without_a_token_it_responds_401_token_missing() -> None:
    client, scheduler, _ = queued_client()

    response = _upload(client, _listing(FEBRUARY), headers={})

    assert (response.status_code, response.json()["error"]["code"]) == (401, "TOKEN_MISSING")
    assert scheduler.scheduled == []


@pytest.mark.parametrize(
    "data", [{"sri_password": PASSWORD}, {"date_from": "2026-01-01"}, {"voucher_types": "01"}]
)
def test_an_unknown_form_field_responds_422_invalid_parameters(data: dict[str, str]) -> None:
    client, scheduler, _ = queued_client()

    response = _upload(client, _listing(FEBRUARY), data)

    assert (response.status_code, response.json()["error"]["code"]) == (422, "INVALID_PARAMETERS")
    assert PASSWORD not in response.text
    assert scheduler.scheduled == []


def test_a_form_part_without_a_name_is_ignored() -> None:
    client, scheduler, _ = queued_client()
    files = [
        ("file", ("listado-recibidos.txt", _listing(FEBRUARY), "text/plain")),
        ("", (None, "")),
    ]

    response = client.post(URL, files=files, data={"download_mode": "PENDING"}, headers=AUTH)

    assert response.status_code == 202
    assert len(scheduler.scheduled) == 1


def test_an_unknown_field_is_still_rejected_next_to_a_part_without_a_name() -> None:
    client, scheduler, _ = queued_client()
    files = [
        ("file", ("listado-recibidos.txt", _listing(FEBRUARY), "text/plain")),
        ("", (None, "")),
    ]

    response = client.post(URL, files=files, data={"sri_password": PASSWORD}, headers=AUTH)

    assert (response.status_code, response.json()["error"]["code"]) == (422, "INVALID_PARAMETERS")
    assert PASSWORD not in response.text
    assert scheduler.scheduled == []


def test_a_missing_file_part_responds_422_invalid_parameters() -> None:
    client, *_ = queued_client()

    response = client.post(URL, data={"download_mode": "ALL"}, headers=AUTH)

    assert (response.status_code, response.json()["error"]["code"]) == (422, "INVALID_PARAMETERS")


@pytest.mark.parametrize("data", [{"download_mode": "all"}, {"identification": "12345"}])
@pytest.mark.tc("US-015/TC-015")
def test_an_invalid_form_value_responds_422_invalid_parameters(data: dict[str, str]) -> None:
    client, scheduler, _ = queued_client()

    response = _upload(client, _listing(FEBRUARY), data)

    assert (response.status_code, response.json()["error"]["code"]) == (422, "INVALID_PARAMETERS")
    assert scheduler.scheduled == []


@pytest.mark.tc("US-015/TC-005")
def test_a_listing_without_the_sri_columns_responds_422_invalid_listing_file() -> None:
    client, scheduler, _ = queued_client()
    columns = [column for column in COLUMNS if column != "IDENTIFICACION_RECEPTOR"]
    content = build_listing([build_row(FEBRUARY)], columns=columns)

    response = _upload(client, content)

    error = response.json()["error"]
    assert (response.status_code, error["code"]) == (422, "INVALID_LISTING_FILE")
    assert "IDENTIFICACION_RECEPTOR" in error["message"]
    assert scheduler.scheduled == []


@pytest.mark.tc("US-015/TC-006")
def test_an_empty_file_responds_422_invalid_listing_file() -> None:
    client, *_ = queued_client()

    response = _upload(client, b"")

    assert (response.status_code, response.json()["error"]["code"]) == (422, "INVALID_LISTING_FILE")


@pytest.mark.tc("US-015/TC-008")
def test_a_listing_with_two_recipients_responds_422_invalid_listing_file() -> None:
    client, *_ = queued_client()
    content = build_listing(
        [build_row(FEBRUARY, recipient=RECIPIENT), build_row(MARCH, recipient="0102030400")]
    )

    response = _upload(client, content)

    error = response.json()["error"]
    assert (response.status_code, error["code"]) == (422, "INVALID_LISTING_FILE")
    assert RECIPIENT not in error["message"]


@pytest.mark.tc("US-015/TC-009")
def test_an_identification_that_does_not_match_responds_422_with_the_recipient_masked() -> None:
    client, scheduler, _ = queued_client()

    response = _upload(client, _listing(FEBRUARY), {"identification": "0102030400"})

    error = response.json()["error"]
    assert (response.status_code, error["code"]) == (422, "LISTING_IDENTIFICATION_MISMATCH")
    assert RECIPIENT not in error["message"]
    assert scheduler.scheduled == []


@pytest.mark.tc("US-015/TC-007")
def test_an_identification_that_matches_is_accepted() -> None:
    client, *_ = queued_client()

    response = _upload(client, _listing(FEBRUARY), {"identification": RECIPIENT})

    assert response.status_code == 202


@pytest.mark.tc("US-015/TC-011")
def test_a_second_upload_while_a_job_is_active_responds_409_with_its_progress() -> None:
    client, scheduler, _ = queued_client()
    first = _upload(client, _listing(FEBRUARY)).json()["job_id"]

    response = _upload(client, _listing(MARCH))

    error = response.json()["error"]
    assert (response.status_code, error["code"]) == (409, "JOB_IN_PROGRESS")
    assert error["details"]["active_job"]["job_id"] == first
    assert len(scheduler.scheduled) == 1


@pytest.mark.tc("US-015/TC-017")
def test_a_file_larger_than_the_limit_responds_413_listing_too_large(tmp_path: Path) -> None:
    client, scheduler = _client_with_limit(tmp_path, 300)

    response = _upload(client, _listing(*[FEBRUARY] * 20))

    error = response.json()["error"]
    assert (response.status_code, error["code"]) == (413, "LISTING_TOO_LARGE")
    assert "300" in error["message"]
    assert scheduler.scheduled == []


@pytest.mark.tc("US-015/TC-018")
def test_a_body_far_beyond_the_limit_is_rejected_from_its_content_length(tmp_path: Path) -> None:
    client, scheduler = _client_with_limit(tmp_path, 300)

    response = _upload(client, b"x" * 200_000)

    assert (response.status_code, response.json()["error"]["code"]) == (413, "LISTING_TOO_LARGE")
    assert scheduler.scheduled == []


@pytest.mark.tc("US-015/TC-018")
def test_a_huge_body_is_rejected_with_413_even_without_a_token(tmp_path: Path) -> None:
    client, scheduler = _client_with_limit(tmp_path, 300)

    response = _upload(client, b"x" * 200_000, headers={})

    assert (response.status_code, response.json()["error"]["code"]) == (413, "LISTING_TOO_LARGE")
    assert scheduler.scheduled == []


@pytest.mark.tc("US-015/TC-007")
def test_the_spaces_around_the_identification_are_ignored() -> None:
    client, *_ = queued_client()

    response = _upload(client, _listing(FEBRUARY), {"identification": f"  {RECIPIENT} "})

    assert response.status_code == 202


@pytest.mark.tc("US-015/TC-012")
def test_a_queued_listing_job_can_be_cancelled() -> None:
    client, *_ = queued_client()
    job_id = _upload(client, _listing(FEBRUARY)).json()["job_id"]

    response = client.delete(f"/v1/downloads/{job_id}", headers=AUTH)

    body = response.json()
    assert (response.status_code, body["status"]) == (200, "CANCELLED")
    assert client.get(f"/v1/downloads/{job_id}", headers=AUTH).json()["kind"] == "LISTING"


@pytest.mark.tc("US-015/TC-017")
def test_a_file_of_exactly_the_limit_is_accepted_and_one_byte_more_is_rejected(
    tmp_path: Path,
) -> None:
    content = _listing(FEBRUARY)
    exact, _ = _client_with_limit(tmp_path / "exacto", len(content))
    one_less, scheduler = _client_with_limit(tmp_path / "menos", len(content) - 1)

    accepted = _upload(exact, content)
    rejected = _upload(one_less, content)

    assert accepted.status_code == 202
    assert (rejected.status_code, rejected.json()["error"]["code"]) == (413, "LISTING_TOO_LARGE")
    assert scheduler.scheduled == []


@pytest.mark.tc("US-015/TC-006")
def test_a_file_with_only_invalid_keys_is_rejected_and_does_not_take_the_turn() -> None:
    client, scheduler, _ = queued_client()
    only_invalid = build_listing([build_row("12345", recipient=RECIPIENT)])

    rejected = _upload(client, only_invalid)
    accepted = _upload(client, _listing(FEBRUARY))

    assert (rejected.status_code, rejected.json()["error"]["code"]) == (422, "INVALID_LISTING_FILE")
    assert accepted.status_code == 202
    assert len(scheduler.scheduled) == 1


@pytest.mark.tc("US-015/TC-017")
def test_a_file_within_the_limit_is_accepted(tmp_path: Path) -> None:
    content = _listing(FEBRUARY)
    client, scheduler = _client_with_limit(tmp_path, len(content) + 100)

    response = _upload(client, content)

    assert response.status_code == 202
    assert len(scheduler.scheduled) == 1


@pytest.mark.tc("US-015/TC-019")
def test_the_uploaded_listing_is_not_kept_on_disk(tmp_path: Path) -> None:
    client, _ = _client_with_limit(tmp_path, 100_000)

    _upload(client, _listing(FEBRUARY))

    assert [path for path in tmp_path.rglob("*") if path.is_file()] == []
