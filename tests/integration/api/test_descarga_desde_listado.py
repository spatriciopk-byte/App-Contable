"""Integración de punta a punta de POST /v1/downloads/from-listing con el ejecutor real y dobles.

Sube el listado con el formato del SRI y comprueba que los XML se descargan por el web service
simulado, que la conciliación llega al trabajo y que el portal nunca se abre.
"""

from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from sri_descargas.domain.authorization_errors import RetriesExhaustedError
from sri_descargas.domain.enums.runner_kind_enum import RunnerKind
from sri_descargas.infrastructure.config.app_settings import AppSettings
from sri_descargas.interfaces.api.app import create_app
from tests.unit.access_key_support import make_access_key
from tests.unit.job_fakes import BlockingRunner, FixedClock, summary
from tests.unit.listing_support import build_listing, build_row
from tests.unit.real_runner_support import NOT_AUTHORIZED, Harness, march_key

from .downloads_support import AUTH, wait_for_jobs

pytestmark = pytest.mark.integration

URL = "/v1/downloads/from-listing"
RECIPIENT = "1710034065"
FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "listados"
_K1, _K2, _K3 = march_key(5, 1), march_key(10, 2), march_key(20, 3)
_FEBRUARY = make_access_key(date(2026, 2, 27), "01", 9)
_CREDIT_NOTE = make_access_key(date(2026, 3, 15), "04", 4)


def _client(harness: Harness) -> tuple[TestClient, object]:
    app = create_app(job_runner=harness.runner, key_states=harness.key_states, clock=FixedClock())
    return TestClient(app), app


def _listing(*keys: str) -> bytes:
    return build_listing([build_row(key, recipient=RECIPIENT) for key in keys])


def _upload(client: TestClient, content: bytes, mode: str | None = None):  # noqa: ANN202
    data = {"download_mode": mode} if mode else {}
    files = {"file": ("listado-recibidos.txt", content, "text/plain")}
    return client.post(URL, files=files, data=data, headers=AUTH)


def _job(client: TestClient, app: object, job_id: str) -> dict:  # type: ignore[type-arg]
    wait_for_jobs(app)  # type: ignore[arg-type]
    return client.get(f"/v1/downloads/{job_id}", headers=AUTH).json()  # type: ignore[no-any-return]


@pytest.mark.tc("US-015/TC-010")
def test_an_uploaded_listing_is_downloaded_and_reconciled_without_opening_the_portal(
    tmp_path: Path,
) -> None:
    harness = Harness(
        tmp_path,
        [],
        responses={_K2: NOT_AUTHORIZED, _K3: RetriesExhaustedError(7, "sin respuesta")},
    )
    client, app = _client(harness)

    job_id = _upload(client, _listing(_K1, _K2, _K3)).json()["job_id"]
    body = _job(client, app, job_id)

    assert (body["kind"], body["status"], body["outcome"]) == (
        "LISTING",
        "COMPLETED",
        "COMPLETED_WITH_MISSING",
    )
    totals = body["summary"]["totals"]
    assert (totals["valid"], totals["downloaded"]) == (3, 1)
    assert (totals["not_authorized"], totals["missing"]) == (1, 1)
    assert harness.session.credentials == []
    assert "open" not in harness.log.events


@pytest.mark.tc("US-015/TC-003")
def test_a_listing_with_several_months_and_types_saves_each_key_in_its_own_month(
    tmp_path: Path,
) -> None:
    harness = Harness(tmp_path, [])
    client, app = _client(harness)

    job_id = _upload(client, _listing(_K1, _FEBRUARY, _CREDIT_NOTE)).json()["job_id"]
    body = _job(client, app, job_id)

    assert body["voucher_types"] == ["01", "04"]
    assert (body["effective_date_from"], body["effective_date_to"]) == ("2026-02-27", "2026-03-15")
    months = sorted(output["month"] for output in body["summary"]["outputs"])
    assert months == ["2026-02", "2026-03"]
    assert body["summary"]["totals"]["outside_requested_period"] == 0


@pytest.mark.tc("US-015/TC-013")
def test_uploading_the_same_listing_twice_does_not_download_again_in_pending_mode(
    tmp_path: Path,
) -> None:
    harness = Harness(tmp_path, [])
    client, app = _client(harness)
    first = _upload(client, _listing(_K1, _K2)).json()["job_id"]
    _job(client, app, first)
    harness.authorization.calls.clear()

    second = _upload(client, _listing(_K1, _K2)).json()["job_id"]
    body = _job(client, app, second)

    assert harness.authorization.calls == []
    assert body["status"] == "COMPLETED"


@pytest.mark.tc("US-015/TC-014")
def test_all_mode_downloads_again_only_what_has_no_xml_on_disk(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [])
    client, app = _client(harness)
    _job(client, app, _upload(client, _listing(_K1, _K2)).json()["job_id"])
    harness.store.saved.remove(_K2)  # el XML ya no está en disco
    harness.authorization.calls.clear()

    _job(client, app, _upload(client, _listing(_K1, _K2), "ALL").json()["job_id"])

    assert harness.authorization.calls == [_K2]


@pytest.mark.tc("US-015/TC-014")
def test_pending_mode_downloads_again_a_key_whose_xml_is_gone(tmp_path: Path) -> None:
    harness = Harness(tmp_path, [])
    client, app = _client(harness)
    _job(client, app, _upload(client, _listing(_K1, _K2)).json()["job_id"])
    harness.store.saved.remove(_K1)
    harness.authorization.calls.clear()

    body = _job(client, app, _upload(client, _listing(_K1, _K2)).json()["job_id"])

    assert harness.authorization.calls == [_K1]
    assert body["summary"]["totals"]["downloaded"] == 2


def test_the_missing_keys_of_a_listing_job_can_be_retried_without_the_portal(
    tmp_path: Path,
) -> None:
    harness = Harness(tmp_path, [], responses={_K2: RetriesExhaustedError(7, "sin respuesta")})
    client, app = _client(harness)
    job_id = _upload(client, _listing(_K1, _K2)).json()["job_id"]
    _job(client, app, job_id)
    harness.authorization.responses.pop(_K2)
    harness.authorization.calls.clear()

    retry = client.post(f"/v1/downloads/{job_id}/retry", headers=AUTH)
    body = _job(client, app, retry.json()["job_id"])

    assert (retry.status_code, body["kind"], body["outcome"]) == (202, "RETRY", "COMPLETED")
    assert harness.authorization.calls == [_K2]
    assert harness.session.credentials == []


@pytest.mark.tc("US-015/TC-001")
def test_the_listing_file_exactly_as_the_sri_delivers_it_is_accepted(tmp_path: Path) -> None:
    sri_file = (FIXTURE / "facturas_ficticias_2026-10.txt").read_bytes()
    content = sri_file.replace(b"0999999999", RECIPIENT.encode("latin-1"))
    harness = Harness(tmp_path, [])
    client, app = _client(harness)

    response = _upload(client, content)
    body = _job(client, app, response.json()["job_id"])

    assert response.status_code == 202
    assert body["status"] == "COMPLETED"
    assert body["summary"]["totals"]["listed"] >= 1


def test_the_listing_file_of_the_sri_with_an_unknown_receptor_is_rejected_with_a_clear_message(
    tmp_path: Path,
) -> None:
    sri_file = (FIXTURE / "facturas_ficticias_2026-10.txt").read_bytes()
    client, _ = _client(Harness(tmp_path, []))

    response = _upload(client, sri_file)

    error = response.json()["error"]
    assert (response.status_code, error["code"]) == (422, "INVALID_LISTING_FILE")
    assert "0999999999" not in error["message"]


@pytest.mark.tc("US-015/TC-012")
def test_a_running_listing_job_can_be_cancelled(tmp_path: Path) -> None:
    runner = BlockingRunner(summary(missing=2))
    app = create_app(job_runner=runner, clock=FixedClock())
    client = TestClient(app)
    job_id = _upload(client, _listing(_K1, _K2)).json()["job_id"]
    assert runner.started.wait(timeout=5)

    response = client.delete(f"/v1/downloads/{job_id}", headers=AUTH)

    assert (response.status_code, response.json()["status"]) == (200, "CANCELLED")


@pytest.mark.tc("US-015/TC-019")
def test_the_audit_log_of_a_listing_job_has_the_masked_identification_and_only_counts(
    tmp_path: Path,
) -> None:
    settings = AppSettings(
        host="localhost",
        port=9100,
        allowlist_file=tmp_path / "lista.toml",
        output_dir=tmp_path / "salida",
        logs_dir=tmp_path / "bitacora",
        profiles_dir=tmp_path / "perfiles",
        runner=RunnerKind.SIMULATED,
        listing_max_bytes=5_242_880,
    )
    harness = Harness(tmp_path, [])
    app = create_app(
        settings=settings,
        job_runner=harness.runner,
        key_states=harness.key_states,
        clock=FixedClock(),
    )
    client = TestClient(app)

    _job(client, app, _upload(client, _listing(_K1, _K2)).json()["job_id"])

    log_files = (tmp_path / "bitacora").rglob("*.log")
    log = "\n".join(path.read_text(encoding="utf-8") for path in log_files)
    assert "descarga-xml" in log
    assert "17xxxxx065" in log
    assert RECIPIENT not in log
    assert _K1 not in log
    assert _K2 not in log
    assert [path for path in tmp_path.rglob("*.txt")] == []
