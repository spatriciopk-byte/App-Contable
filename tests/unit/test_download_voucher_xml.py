"""Pruebas unitarias de DownloadVoucherXml: orquestación con dobles, sin ramas por tipo."""

from datetime import date
from pathlib import Path
from threading import Event

import pytest

from sri_descargas.application.use_cases.download_voucher_xml import DownloadVoucherXml
from sri_descargas.domain.authorization_errors import (
    AuthorizationServiceError,
    InvalidVoucherXmlError,
    RetriesExhaustedError,
)
from sri_descargas.domain.authorization_response import AuthorizationResponse, CountedAuthorization
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.existing_xml_state_enum import ExistingXmlState
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import NotDownloadedKey, SriMessage
from tests.unit.access_key_support import make_access_key

_RUC = "1790012345001"
_AUTHORIZED = AuthorizationResponse("AUTORIZADO", "1", "2026-10-21", "PRODUCCIÓN", "<factura/>", ())


class FakeAuthorization:
    """Servicio de prueba: responde lo programado para cada clave y anota las consultas."""

    def __init__(
        self, response: AuthorizationResponse | Exception = _AUTHORIZED, attempts: int = 1
    ) -> None:
        """Recibe la respuesta (o el error) y los intentos que informa."""
        self.response = response
        self.attempts = attempts
        self.calls: list[str] = []

    def authorize_counted(self, access_key: str) -> CountedAuthorization:
        self.calls.append(access_key)
        if isinstance(self.response, Exception):
            raise self.response
        return CountedAuthorization(self.response, self.attempts)


class FakeStore:
    """Almacén de prueba: guarda en memoria y puede simular XML existentes o fallos."""

    def __init__(self, existing: dict[str, ExistingXmlState] | None = None) -> None:
        """Recibe el estado de los XML que ya existirían."""
        self.existing = existing or {}
        self.saved: list[str] = []
        self.save_error: Exception | None = None

    def save(self, identification: str, access_key: str, response: AuthorizationResponse) -> Path:
        if self.save_error is not None:
            raise self.save_error
        self.saved.append(access_key)
        return Path(f"{access_key}.xml")

    def existing_state(self, identification: str, access_key: str) -> ExistingXmlState:
        return self.existing.get(access_key, ExistingXmlState.ABSENT)


class FakeKeyStates:
    """Repositorio de prueba que anota lo registrado."""

    def __init__(self) -> None:
        """Empieza vacío."""
        self.recorded: dict[str, tuple[NotDownloadedKey, ...]] = {}

    def record(self, job_id: str, keys: tuple[NotDownloadedKey, ...]) -> None:
        self.recorded[job_id] = keys

    def missing_keys(self, job_id: str) -> tuple[NotDownloadedKey, ...]:
        return ()


def _key(day: int = 20, voucher_type: str = "01", sequence: int = 1) -> str:
    return make_access_key(date(2026, 10, day), voucher_type=voucher_type, sequence=sequence)


def _use_case(
    authorization: FakeAuthorization,
    store: FakeStore | None = None,
    key_states: FakeKeyStates | None = None,
) -> DownloadVoucherXml:
    return DownloadVoucherXml(authorization, store or FakeStore(), key_states)


def test_an_authorized_key_is_saved_and_reported_as_downloaded() -> None:
    store, authorization = FakeStore(), FakeAuthorization(attempts=2)
    key = _key()

    result = _use_case(authorization, store).execute(_RUC, key)

    assert (result.downloaded, result.reused, result.attempts) == (True, False, 2)
    assert result.not_downloaded is None
    assert store.saved == [key]
    assert authorization.calls == [key]


def test_an_existing_valid_xml_is_reused_without_querying_the_web_service() -> None:
    key = _key()
    store = FakeStore({key: ExistingXmlState.VALID})
    authorization = FakeAuthorization()

    result = _use_case(authorization, store).execute(_RUC, key)

    assert (result.downloaded, result.reused, result.attempts) == (True, True, 0)
    assert authorization.calls == []
    assert store.saved == []


def test_an_existing_invalid_xml_is_downloaded_again() -> None:
    key = _key()
    store = FakeStore({key: ExistingXmlState.INVALID})
    authorization = FakeAuthorization()

    result = _use_case(authorization, store).execute(_RUC, key)

    assert result.downloaded
    assert not result.reused
    assert authorization.calls == [key]
    assert store.saved == [key]


def test_a_not_authorized_key_keeps_the_sri_status_and_message_and_is_not_saved() -> None:
    message = SriMessage("39", "FIRMA INVALIDA", "detalle")
    response = AuthorizationResponse("NO AUTORIZADO", None, None, None, None, (message,))
    store, key = FakeStore(), _key()

    result = _use_case(FakeAuthorization(response, attempts=3), store).execute(_RUC, key)

    missing = result.not_downloaded
    assert missing is not None
    assert (missing.status, missing.reason, missing.sri_message, missing.attempts) == (
        KeyFinalStatus.NOT_AUTHORIZED,
        "NO AUTORIZADO",
        message,
        3,
    )
    assert not result.downloaded
    assert store.saved == []


def test_message_80_leaves_the_key_missing_as_out_of_range() -> None:
    message = SriMessage("80", "ERROR EN LA ESTRUCTURA DE LA CLAVE DE ACCESO", "fuera de rango")
    response = AuthorizationResponse("RECHAZADA", None, None, None, None, (message,))

    result = _use_case(FakeAuthorization(response)).execute(_RUC, _key())

    assert result.not_downloaded is not None
    assert result.not_downloaded.status is KeyFinalStatus.MISSING
    assert result.not_downloaded.reason == "DATE_OUT_OF_RANGE"
    assert result.not_downloaded.sri_message == message


def test_exhausted_retries_leave_the_key_missing_with_the_network_reason() -> None:
    authorization = FakeAuthorization(RetriesExhaustedError(7, "fallo pasajero"))

    result = _use_case(authorization).execute(_RUC, _key())

    missing = result.not_downloaded
    assert missing is not None
    assert (missing.status, missing.reason, missing.attempts) == (
        KeyFinalStatus.MISSING,
        "RETRIES_EXHAUSTED",
        7,
    )
    assert missing.sri_message is None


def test_a_voucher_that_is_not_valid_xml_leaves_the_key_missing() -> None:
    store = FakeStore()
    store.save_error = InvalidVoucherXmlError("mal formado")

    result = _use_case(FakeAuthorization(attempts=2), store).execute(_RUC, _key())

    assert result.not_downloaded is not None
    assert (result.not_downloaded.status, result.not_downloaded.reason) == (
        KeyFinalStatus.MISSING,
        "INVALID_XML",
    )
    assert result.not_downloaded.attempts == 2


def test_a_storage_error_stops_the_work_instead_of_being_hidden() -> None:
    store = FakeStore()
    store.save_error = JobFailedError(ErrorCode.STORAGE_ERROR, "disco lleno")

    with pytest.raises(JobFailedError) as error:
        _use_case(FakeAuthorization(), store).execute(_RUC, _key())

    assert error.value.code is ErrorCode.STORAGE_ERROR


def test_a_definitive_service_error_fails_the_job_as_sri_unavailable() -> None:
    authorization = FakeAuthorization(AuthorizationServiceError("HTTP 403"))

    with pytest.raises(JobFailedError) as error:
        _use_case(authorization).execute(_RUC, _key())

    assert error.value.code is ErrorCode.SRI_UNAVAILABLE


@pytest.mark.parametrize("voucher_type", ["01", "03", "04", "05", "07"])
def test_every_voucher_type_follows_the_same_flow(voucher_type: str) -> None:
    store, key = FakeStore(), _key(voucher_type=voucher_type)

    result = _use_case(FakeAuthorization(), store).execute(_RUC, key)

    assert result.downloaded
    assert store.saved == [key]


def test_execute_all_returns_one_result_per_key_in_order_and_records_the_missing_ones() -> None:
    keys = [_key(day=10 + n, sequence=n) for n in range(1, 5)]
    response = AuthorizationResponse("NO AUTORIZADO", None, None, None, None, ())
    key_states = FakeKeyStates()

    class Mixed(FakeAuthorization):
        def authorize_counted(self, access_key: str) -> CountedAuthorization:
            self.calls.append(access_key)
            return CountedAuthorization(response if access_key == keys[1] else _AUTHORIZED, 1)

    results = _use_case(Mixed(), key_states=key_states).execute_all("job-1", _RUC, keys)

    assert [r.access_key for r in results] == keys
    assert [r.downloaded for r in results] == [True, False, True, True]
    assert [k.access_key for k in key_states.recorded["job-1"]] == [keys[1]]


def test_execute_all_stops_taking_new_keys_when_the_job_is_cancelled() -> None:
    keys = [_key(day=10 + n, sequence=n) for n in range(1, 6)]
    cancel = Event()
    cancel.set()
    authorization = FakeAuthorization()

    results = _use_case(authorization).execute_all("job-1", _RUC, keys, cancel=cancel)

    assert results == ()
    assert authorization.calls == []


def test_execute_all_without_a_repository_just_returns_the_results() -> None:
    keys = [_key(sequence=1)]

    results = _use_case(FakeAuthorization()).execute_all("job-1", _RUC, keys)

    assert len(results) == 1


def test_execute_all_still_records_what_was_missing_when_a_key_fails_hard() -> None:
    keys = [_key(day=11, sequence=1), _key(day=12, sequence=2)]
    key_states = FakeKeyStates()
    store = FakeStore()
    store.save_error = JobFailedError(ErrorCode.STORAGE_ERROR, "disco lleno")

    with pytest.raises(JobFailedError):
        _use_case(FakeAuthorization(), store, key_states).execute_all("job-1", _RUC, keys)

    assert "job-1" in key_states.recorded


def test_execute_all_reports_each_result_as_soon_as_it_is_ready() -> None:
    keys = [_key(day=10 + n, sequence=n) for n in range(1, 4)]
    seen: list[str] = []

    results = _use_case(FakeAuthorization()).execute_all(
        "job-1", _RUC, keys, on_result=lambda result: seen.append(result.access_key)
    )

    assert sorted(seen) == sorted(keys)
    assert len(results) == 3


def test_a_failure_in_the_result_callback_stops_the_work_as_a_hard_error() -> None:
    keys = [_key(sequence=1)]

    def failing(result: object) -> None:
        raise RuntimeError("falla al guardar el estado")

    with pytest.raises(RuntimeError):
        _use_case(FakeAuthorization()).execute_all("job-1", _RUC, keys, on_result=failing)
