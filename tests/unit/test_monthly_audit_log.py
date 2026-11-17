"""Pruebas unitarias de la bitácora mensual: formatos, mes, retención y evento de fin."""

import json
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.run_result_enum import RunResult
from sri_descargas.infrastructure.logging.monthly_audit_log import MonthlyAuditLog
from tests.unit.job_fakes import FixedClock

_ECUADOR = timezone(timedelta(hours=-5))
_NOW = datetime(2026, 11, 13, 15, 30, 12, 482000, tzinfo=_ECUADOR)
_RUC = "1790012345001"
_PASSWORD = "Cl4ve-F1ctic1a"  # pragma: allowlist secret
_PREFIX = "2026-11-13 15:30:12.482 -05:00 | a3f9c2d1 | RUC 17xxxxxxxx001"


def _log(tmp_path: Path, clock: FixedClock | None = None) -> MonthlyAuditLog:
    return MonthlyAuditLog(tmp_path, clock or FixedClock(_NOW), lambda: "a3f9c2d1")


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def _text(tmp_path: Path) -> list[str]:
    return _lines(tmp_path / "2026-11" / "bitacora_2026-11.log")


def _json(tmp_path: Path) -> list[str]:
    return _lines(tmp_path / "2026-11" / "bitacora_2026-11.jsonl")


def test_start_run_returns_the_run_id_and_writes_the_start_event(tmp_path: Path) -> None:
    run_id = _log(tmp_path).start_run(_RUC)

    assert run_id == "a3f9c2d1"
    assert _text(tmp_path) == [f"{_PREFIX} | INICIO | Inicio de la ejecución"]


def test_record_writes_a_text_line_with_step_status_and_detail(tmp_path: Path) -> None:
    log = _log(tmp_path)
    run_id = log.start_run(_RUC)

    log.record(run_id, 3, "login", AuditStatus.OK, "Sesión iniciada")

    assert _text(tmp_path)[-1] == f"{_PREFIX} | p03 login | OK | Sesión iniciada"


def test_log_and_jsonl_have_the_same_events_and_jsonl_is_utf8(tmp_path: Path) -> None:
    log = _log(tmp_path)
    run_id = log.start_run(_RUC)
    log.record(run_id, 3, "login", AuditStatus.OK, "Sesión iniciada")

    records = [json.loads(line) for line in _json(tmp_path)]

    assert len(records) == len(_text(tmp_path)) == 2
    assert records[1] == {
        "timestamp": "2026-11-13T15:30:12.482-05:00",
        "run_id": "a3f9c2d1",
        "identification": "17xxxxxxxx001",
        "step_number": 3,
        "step_name": "login",
        "status": "OK",
        "detail": "Sesión iniciada",
        "screenshot_path": None,
        "result": None,
    }
    jsonl = tmp_path / "2026-11" / "bitacora_2026-11.jsonl"
    assert "Sesión" in jsonl.read_text(encoding="utf-8")


def test_the_month_folder_is_decided_by_the_event_date(tmp_path: Path) -> None:
    clock = FixedClock(_NOW)
    log = _log(tmp_path, clock)
    run_id = log.start_run(_RUC)

    clock.advance(20 * 24 * 3600)
    log.record(run_id, 1, "consulta", AuditStatus.OK, "Listado obtenido")

    assert len(_text(tmp_path)) == 1
    assert len(_lines(tmp_path / "2026-12" / "bitacora_2026-12.log")) == 1
    assert (tmp_path / "2026-12" / "bitacora_2026-12.jsonl").exists()


def test_finish_run_writes_the_end_event_with_result_and_last_step(tmp_path: Path) -> None:
    log = _log(tmp_path)
    run_id = log.start_run(_RUC)

    event = log.finish_run(run_id, RunResult.FAILED, "p05 consulta-2026-10")

    assert event.status is AuditStatus.END
    assert event.result is RunResult.FAILED
    assert _text(tmp_path)[-1] == (
        f"{_PREFIX} | FIN | FALLIDO | Último paso alcanzado: p05 consulta-2026-10"
    )
    last = json.loads(_json(tmp_path)[-1])
    assert last["result"] == "FALLIDO"
    assert last["status"] == "FIN"


def test_finish_run_without_steps_says_so(tmp_path: Path) -> None:
    log = _log(tmp_path)
    run_id = log.start_run(_RUC)

    event = log.finish_run(run_id, RunResult.INTERRUPTED, None)

    assert event.detail == "Ningún paso alcanzado"


def test_finish_run_twice_writes_only_one_end_event(tmp_path: Path) -> None:
    log = _log(tmp_path)
    run_id = log.start_run(_RUC)

    log.finish_run(run_id, RunResult.SUCCESS, "p01 login")
    log.finish_run(run_id, RunResult.INTERRUPTED, "p01 login")

    assert len([line for line in _text(tmp_path) if "| FIN |" in line]) == 1


def test_unknown_run_is_rejected(tmp_path: Path) -> None:
    with pytest.raises(KeyError):
        _log(tmp_path).record("deadbeef", 1, "login", AuditStatus.OK, "x")


def test_the_full_identification_and_the_password_never_reach_the_files(tmp_path: Path) -> None:
    log = _log(tmp_path)
    run_id = log.start_run(_RUC)
    log.record(run_id, 1, "login", AuditStatus.OK, "ok")
    log.finish_run(run_id, RunResult.SUCCESS, "p01 login")

    for file in (tmp_path / "2026-11").iterdir():
        content = file.read_text(encoding="utf-8")
        assert _RUC not in content
        assert _PASSWORD not in content


def test_a_multiline_detail_stays_in_one_text_line(tmp_path: Path) -> None:
    log = _log(tmp_path)
    run_id = log.start_run(_RUC)

    log.record(run_id, 1, "login", AuditStatus.ERROR, "línea uno\nlínea dos")

    assert len(_text(tmp_path)) == 2


def test_default_run_ids_are_eight_hexadecimal_characters(tmp_path: Path) -> None:
    run_id = MonthlyAuditLog(tmp_path, FixedClock(_NOW)).start_run(_RUC)

    assert len(run_id) == 8
    assert int(run_id, 16) >= 0


def test_retention_removes_months_older_than_twelve_months_with_their_content(
    tmp_path: Path,
) -> None:
    for month in ("2025-09", "2025-10", "2025-11", "2026-10"):
        (tmp_path / month / "capturas").mkdir(parents=True)
        (tmp_path / month / f"bitacora_{month}.log").write_text("x", encoding="utf-8")

    _log(tmp_path)

    assert sorted(p.name for p in tmp_path.iterdir()) == ["2025-11", "2026-10"]


def test_retention_ignores_files_and_folders_that_are_not_months(tmp_path: Path) -> None:
    (tmp_path / "otros").mkdir()
    (tmp_path / "2020-13x").mkdir()
    (tmp_path / "nota.txt").write_text("x", encoding="utf-8")

    _log(tmp_path)

    assert sorted(p.name for p in tmp_path.iterdir()) == ["2020-13x", "nota.txt", "otros"]


def test_retention_counts_months_across_the_year_boundary(tmp_path: Path) -> None:
    (tmp_path / "2025-01").mkdir()
    (tmp_path / "2025-02").mkdir()

    MonthlyAuditLog(tmp_path, FixedClock(datetime(2026, 2, 1, tzinfo=UTC)))

    assert [p.name for p in tmp_path.iterdir()] == ["2025-02"]


def test_retention_does_nothing_when_the_logs_folder_does_not_exist(tmp_path: Path) -> None:
    MonthlyAuditLog(tmp_path / "no-existe", FixedClock(_NOW))
