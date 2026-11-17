"""Pruebas unitarias del evento de bitácora: RUC oculto, id de ejecución y pasos pNN."""

from dataclasses import FrozenInstanceError, fields
from datetime import UTC, datetime, timedelta, timezone

import pytest

from sri_descargas.domain.audit_event import AuditEvent
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.run_result_enum import RunResult

_ECUADOR = timezone(timedelta(hours=-5))
_NOW = datetime(2026, 11, 13, 15, 30, 12, 482000, tzinfo=_ECUADOR)


def _event(**overrides: object) -> AuditEvent:
    values: dict[str, object] = {
        "timestamp": _NOW,
        "run_id": "a3f9c2d1",
        "identification": "1790012345001",
        "step_number": 3,
        "step_name": "login",
        "status": AuditStatus.OK,
        "detail": "Sesión iniciada",
    }
    values.update(overrides)
    return AuditEvent(**values)  # type: ignore[arg-type]


def test_status_labels_are_the_spanish_log_text() -> None:
    assert [s.value for s in AuditStatus] == ["INICIO", "OK", "ERROR", "CAPTCHA", "FIN"]
    assert [r.value for r in RunResult] == ["EXITOSO", "FALLIDO", "INTERRUMPIDO"]


def test_identification_is_masked_keeping_two_first_and_three_last_digits() -> None:
    assert _event().identification == "17xxxxxxxx001"


def test_identification_already_masked_stays_the_same() -> None:
    assert _event(identification="17xxxxxxxx001").identification == "17xxxxxxxx001"


def test_full_identification_never_appears_in_the_event() -> None:
    assert "1790012345001" not in repr(_event())


@pytest.mark.parametrize("run_id", ["a3f9c2d1", "00000000", "ffffffff"])
def test_accepts_run_id_of_eight_hexadecimal_characters(run_id: str) -> None:
    assert _event(run_id=run_id).run_id == run_id


@pytest.mark.parametrize("run_id", ["", "a3f9c2d", "a3f9c2d12", "A3F9C2D1", "g3f9c2d1"])
def test_rejects_run_id_with_wrong_format(run_id: str) -> None:
    with pytest.raises(ValueError, match="run_id"):
        _event(run_id=run_id)


@pytest.mark.parametrize(("number", "label"), [(0, "p00"), (3, "p03"), (12, "p12"), (99, "p99")])
def test_step_label_numbers_the_step_with_two_digits(number: int, label: str) -> None:
    assert _event(step_number=number).step_label == f"{label} login"


@pytest.mark.parametrize("number", [-1, 100])
def test_rejects_step_number_out_of_range(number: int) -> None:
    with pytest.raises(ValueError, match="step_number"):
        _event(step_number=number)


def test_event_without_step_has_no_step_label() -> None:
    event = _event(step_number=None, step_name=None, status=AuditStatus.START)

    assert event.step_label is None


def test_rejects_timestamp_without_time_zone() -> None:
    with pytest.raises(ValueError, match="timestamp"):
        _event(timestamp=datetime(2026, 11, 13, 15, 30))  # noqa: DTZ001


def test_screenshot_path_is_optional_and_defaults_to_none() -> None:
    assert _event().screenshot_path is None


def test_event_is_immutable() -> None:
    event = _event(timestamp=datetime.now(UTC))

    with pytest.raises(FrozenInstanceError):
        event.detail = "otro"  # type: ignore[misc]


def test_result_is_optional_and_only_the_end_event_carries_it() -> None:
    assert _event().result is None
    end = _event(step_number=None, step_name=None, status=AuditStatus.END, result=RunResult.FAILED)
    assert end.result is RunResult.FAILED


def test_event_has_no_field_that_could_carry_credentials() -> None:
    names = {f.name for f in fields(AuditEvent)}

    assert not {"password", "clave", "token"} & names
