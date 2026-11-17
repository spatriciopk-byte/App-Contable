"""Pruebas unitarias de los reintentos con espera creciente y del límite de consultas."""

import threading
import time

import pytest

from sri_descargas.application.ports.authorization_service import AuthorizationService
from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.domain.authorization_errors import (
    AuthorizationServiceError,
    RetriesExhaustedError,
    TransientAuthorizationError,
)
from sri_descargas.domain.authorization_response import AuthorizationResponse
from sri_descargas.domain.outbound_url_guard import OutboundUrlBlockedError, OutboundUrlGuard
from sri_descargas.infrastructure.http.retry_policy import (
    ConcurrencyLimiter,
    RetryingAuthorizationService,
    RetryPolicy,
)

_RESPONSE = AuthorizationResponse("AUTORIZADO", None, None, None, "<factura/>", ())
_KEY = "0" * 49


class Flaky:
    """Servicio de prueba que falla ``failures`` veces con el error indicado y luego responde."""

    def __init__(self, failures: int, error: Exception | None = None) -> None:
        """Define cuántos fallos da antes de responder bien."""
        self.failures = failures
        self.error = error or TransientAuthorizationError("fallo pasajero")
        self.calls = 0

    def authorize(self, access_key: str) -> AuthorizationResponse:
        self.calls += 1
        if self.calls <= self.failures:
            raise self.error
        return _RESPONSE


class Sleeps:
    """Espera de prueba: anota cada pausa sin esperar de verdad."""

    def __init__(self) -> None:
        """Empieza sin pausas."""
        self.waits: list[float] = []

    def __call__(self, seconds: float) -> None:
        self.waits.append(seconds)


def _service(
    inner: Flaky, sleeps: Sleeps, limiter: ConcurrencyLimiter | None = None, **policy: float
) -> RetryingAuthorizationService:
    return RetryingAuthorizationService(inner, RetryPolicy(sleep=sleeps, **policy), limiter)  # type: ignore[arg-type]


def test_a_successful_query_is_made_once_without_waiting() -> None:
    sleeps = Sleeps()

    counted = _service(Flaky(0), sleeps).authorize_counted(_KEY)

    assert (counted.response, counted.attempts) == (_RESPONSE, 1)
    assert sleeps.waits == []


def test_a_transient_failure_is_retried_after_a_growing_wait() -> None:
    sleeps, inner = Sleeps(), Flaky(2)

    counted = _service(inner, sleeps).authorize_counted(_KEY)

    assert counted.attempts == 3
    assert sleeps.waits == [1, 2]


def test_six_retries_wait_one_to_thirty_two_seconds_and_then_give_up() -> None:
    sleeps, inner = Sleeps(), Flaky(100)

    with pytest.raises(RetriesExhaustedError) as error:
        _service(inner, sleeps).authorize_counted(_KEY)

    assert sleeps.waits == [1, 2, 4, 8, 16, 32]
    assert inner.calls == error.value.attempts == 7
    assert "fallo pasajero" in error.value.reason


def test_the_wait_never_goes_beyond_the_maximum() -> None:
    sleeps = Sleeps()

    with pytest.raises(RetriesExhaustedError):
        _service(Flaky(100), sleeps, base_delay=10, max_delay=25).authorize_counted(_KEY)

    assert sleeps.waits == [10, 20, 25, 25, 25, 25]


def test_the_number_of_retries_can_be_changed() -> None:
    sleeps, inner = Sleeps(), Flaky(100)

    with pytest.raises(RetriesExhaustedError):
        _service(inner, sleeps, max_retries=2).authorize_counted(_KEY)

    assert inner.calls == 3
    assert sleeps.waits == [1, 2]


@pytest.mark.parametrize(
    "definitive",
    [
        AuthorizationServiceError("HTTP 404"),
        OutboundUrlBlockedError("otro.example.com"),
    ],
)
def test_definitive_errors_are_not_retried(definitive: Exception) -> None:
    sleeps, inner = Sleeps(), Flaky(100, definitive)

    with pytest.raises(type(definitive)):
        _service(inner, sleeps).authorize_counted(_KEY)

    assert inner.calls == 1
    assert sleeps.waits == []


def test_the_decorator_also_works_as_a_plain_authorization_service() -> None:
    service: AuthorizationService = _service(Flaky(1), Sleeps())

    assert service.authorize(_KEY) == _RESPONSE


def test_a_policy_with_invalid_values_is_rejected() -> None:
    with pytest.raises(ValueError, match="reintentos"):
        RetryPolicy(max_retries=-1)
    with pytest.raises(ValueError, match="espera"):
        RetryPolicy(base_delay=0)
    with pytest.raises(ValueError, match="espera"):
        RetryPolicy(base_delay=5, max_delay=1)


def test_the_blocked_url_error_comes_from_the_allowlist_guard() -> None:
    guard = OutboundUrlGuard(Allowlist(allowed_domains=("cel.sri.gob.ec",)))

    with pytest.raises(OutboundUrlBlockedError):
        guard.check("https://otro.example.com/ws")


def test_no_more_queries_than_the_limit_run_at_the_same_time() -> None:
    limiter = ConcurrencyLimiter(2)
    state = {"now": 0, "max": 0}
    lock = threading.Lock()

    def operation() -> None:
        with limiter.slot():
            with lock:
                state["now"] += 1
                state["max"] = max(state["max"], state["now"])
            time.sleep(0.02)
            with lock:
                state["now"] -= 1

    threads = [threading.Thread(target=operation) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=5)

    assert 1 <= state["max"] <= 2


def test_a_slot_is_released_when_the_query_fails() -> None:
    limiter = ConcurrencyLimiter(1)

    with pytest.raises(RuntimeError), limiter.slot():
        raise RuntimeError("falla")

    with limiter.slot():
        pass


def test_the_limiter_is_applied_around_every_attempt() -> None:
    limiter = ConcurrencyLimiter(1)
    inner = Flaky(1)
    held: list[bool] = []

    original = inner.authorize

    def probing(access_key: str) -> AuthorizationResponse:
        held.append(limiter.active == 1)
        return original(access_key)

    inner.authorize = probing  # type: ignore[method-assign]

    _service(inner, Sleeps(), limiter).authorize_counted(_KEY)

    assert held == [True, True]


def test_the_limit_must_be_positive() -> None:
    with pytest.raises(ValueError, match="límite"):
        ConcurrencyLimiter(0)
