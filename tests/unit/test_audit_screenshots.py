"""Pruebas unitarias de las capturas de la bitácora: solo en eventos ERROR, con nombre y ruta."""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.run_result_enum import RunResult
from sri_descargas.infrastructure.logging.monthly_audit_log import MonthlyAuditLog
from tests.unit.job_fakes import FixedClock

_NOW = datetime(2026, 11, 13, 15, 30, 41, 105000, tzinfo=timezone(timedelta(hours=-5)))
_NAME = "20261113-153041-105_a3f9c2d1_p05_consulta-2026-10.png"
_SHOT = "capturas\\" + _NAME


class FileCapturer:
    """Capturador de prueba: escribe un archivo y recuerda dónde."""

    def __init__(self) -> None:
        """Empieza sin capturas."""
        self.destinations: list[Path] = []

    def capture(self, destination: Path) -> None:
        self.destinations.append(destination)
        destination.write_bytes(b"png")


class BrokenCapturer:
    """Capturador que falla, como un navegador ya cerrado."""

    def capture(self, destination: Path) -> None:
        raise RuntimeError("navegador cerrado")


def _log(tmp_path: Path, capturer: object) -> MonthlyAuditLog:
    return MonthlyAuditLog(tmp_path, FixedClock(_NOW), lambda: "a3f9c2d1", capturer)  # type: ignore[arg-type]


@pytest.mark.parametrize("status", [AuditStatus.OK, AuditStatus.CAPTCHA, AuditStatus.START])
def test_no_screenshot_for_events_other_than_error(tmp_path: Path, status: AuditStatus) -> None:
    capturer = FileCapturer()
    log = _log(tmp_path, capturer)
    run_id = log.start_run("1790012345001")

    event = log.record(run_id, 3, "login", status, "detalle")
    log.finish_run(run_id, RunResult.SUCCESS, "p03 login")

    assert capturer.destinations == []
    assert event.screenshot_path is None
    assert not (tmp_path / "2026-11" / "capturas").exists()


def test_an_error_event_takes_a_screenshot_with_the_standard_name(tmp_path: Path) -> None:
    capturer = FileCapturer()
    log = _log(tmp_path, capturer)
    run_id = log.start_run("1790012345001")

    event = log.record(run_id, 5, "consulta-2026-10", AuditStatus.ERROR, "Tiempo agotado")

    expected = tmp_path / "2026-11" / "capturas" / _NAME
    assert capturer.destinations == [expected]
    assert expected.read_bytes() == b"png"
    assert event.screenshot_path == _SHOT


def test_the_screenshot_path_travels_in_the_text_line_and_in_the_json(tmp_path: Path) -> None:
    log = _log(tmp_path, FileCapturer())
    run_id = log.start_run("1790012345001")

    log.record(run_id, 5, "consulta-2026-10", AuditStatus.ERROR, "Tiempo agotado")

    folder = tmp_path / "2026-11"
    text = (folder / "bitacora_2026-11.log").read_text(encoding="utf-8").splitlines()[-1]
    record = json.loads(
        (folder / "bitacora_2026-11.jsonl").read_text(encoding="utf-8").splitlines()[-1]
    )
    assert text.endswith(f"| Tiempo agotado | {_SHOT}")
    assert record["screenshot_path"] == _SHOT


def test_the_step_name_is_lowercase_without_accents_and_with_hyphens(tmp_path: Path) -> None:
    capturer = FileCapturer()
    log = _log(tmp_path, capturer)
    run_id = log.start_run("1790012345001")

    log.record(run_id, 7, "Consulta Período  Ñandú", AuditStatus.ERROR, "x")

    assert capturer.destinations[0].name.endswith("_p07_consulta-periodo-nandu.png")


def test_a_failed_capture_still_records_the_event_with_the_reason(tmp_path: Path) -> None:
    log = _log(tmp_path, BrokenCapturer())
    run_id = log.start_run("1790012345001")

    event = log.record(run_id, 5, "consulta", AuditStatus.ERROR, "Tiempo agotado")

    assert event.status is AuditStatus.ERROR
    assert event.screenshot_path is None
    assert "Tiempo agotado" in event.detail
    assert "RuntimeError" in event.detail
    assert "captura" in event.detail


def test_an_error_without_capturer_is_recorded_without_screenshot(tmp_path: Path) -> None:
    log = MonthlyAuditLog(tmp_path, FixedClock(_NOW), lambda: "a3f9c2d1")
    run_id = log.start_run("1790012345001")

    event = log.record(run_id, 5, "consulta", AuditStatus.ERROR, "Tiempo agotado")

    assert event.screenshot_path is None
    assert event.detail == "Tiempo agotado"
