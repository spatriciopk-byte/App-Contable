"""Pruebas unitarias del listador que reinicia la sesión cuando el portal rechaza el captcha."""

from collections.abc import Iterator
from contextlib import contextmanager
from threading import Event

import pytest

from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.job_errors import CaptchaRejectedError, JobFailedError
from sri_descargas.domain.job_models import Progress
from sri_descargas.domain.portal_credentials import PortalCredentials
from sri_descargas.infrastructure.sri_portal.reconnecting_listing_fetcher import (
    ReconnectingListingFetcher,
)

_CREDENTIALS = PortalCredentials("1790012345001", "Cl4ve-F1ctic1a")  # pragma: allowlist secret
_INVOICE = VoucherType.INVOICE
_REJECTED = CaptchaRejectedError(
    ErrorCode.SRI_UNAVAILABLE, "El portal respondió: Captcha incorrecta"
)


class FakeSession:
    """Sesión de prueba: cuenta cuántas veces se abre y se cierra, y puede fallar al abrir."""

    def __init__(self, fail_on_open: int | None = None) -> None:
        """Define en qué apertura debe fallar el login, si debe."""
        self.opened = 0
        self.closed = 0
        self._fail_on_open = fail_on_open

    @contextmanager
    def open(self, credentials: PortalCredentials, reporter: object) -> Iterator[int]:
        self.opened += 1
        if self._fail_on_open == self.opened:
            raise JobFailedError(ErrorCode.SRI_CREDENTIALS_REJECTED, "credenciales rechazadas")
        try:
            yield self.opened
        finally:
            self.closed += 1


class ScriptedFetcher:
    """Listador de prueba: entrega en orden resultados o errores y anota cada consulta."""

    def __init__(
        self, script: list[bytes | Exception], calls: list[tuple[int, int | None]]
    ) -> None:
        """Recibe lo que entregará, en orden, y dónde anotar las consultas."""
        self._script = script
        self._calls = calls

    def ensure_enabled(self, voucher_type: VoucherType) -> None:
        if voucher_type is not _INVOICE:
            raise JobFailedError(ErrorCode.INTERNAL_ERROR, "tipo no habilitado")

    def fetch(self, voucher_type: VoucherType, year: int, month: int, day: int | None) -> bytes:
        self._calls.append((month, day))
        step = self._script.pop(0)
        if isinstance(step, Exception):
            raise step
        return step


class _Reporter:
    def report(self, progress: Progress) -> None:
        return None

    def awaiting_captcha(self) -> None:
        return None

    def captcha_resolved(self) -> None:
        return None


class _Harness:
    def __init__(
        self,
        script: list[bytes | Exception],
        waits: tuple[float, ...] = (20.0, 40.0),
        cancel: Event | None = None,
        fail_on_open: int | None = None,
    ) -> None:
        self.session = FakeSession(fail_on_open)
        self.calls: list[tuple[int, int | None]] = []
        self.sleeps: list[float] = []
        self.steps: list[tuple[int, str, AuditStatus, str]] = []
        self.cancel = cancel
        self.fetcher = ReconnectingListingFetcher(
            self.session,
            _CREDENTIALS,
            _Reporter(),
            lambda page: ScriptedFetcher(script, self.calls),
            record=lambda *step: self.steps.append(step),
            cancel=cancel,
            waits=waits,
            sleep=self.sleeps.append,
        )


def test_without_a_rejected_captcha_the_session_is_opened_once() -> None:
    harness = _Harness([b"listado"])
    harness.fetcher.open()

    assert harness.fetcher.fetch(_INVOICE, 2026, 11, 3) == b"listado"

    harness.fetcher.close()
    assert (harness.session.opened, harness.session.closed) == (1, 1)


def test_a_rejected_captcha_waits_logs_in_again_and_repeats_the_same_query() -> None:
    harness = _Harness([_REJECTED, _REJECTED, b"ok"])
    harness.fetcher.open()

    content = harness.fetcher.fetch(_INVOICE, 2026, 11, 12)

    harness.fetcher.close()
    assert content == b"ok"
    assert harness.calls == [(11, 12)] * 3
    assert (harness.session.opened, harness.session.closed) == (3, 3)
    assert sum(harness.sleeps) == 60  # 20 s y 40 s, esperados de a un segundo
    assert [step[1] for step in harness.steps] == ["listado-reintento"] * 2
    assert "reintento 1 de 2" in harness.steps[0][3]
    assert "Captcha incorrecta" in harness.steps[0][3]


def test_when_the_waits_run_out_the_sri_error_reaches_the_job() -> None:
    harness = _Harness([_REJECTED, _REJECTED, _REJECTED])
    harness.fetcher.open()

    with pytest.raises(CaptchaRejectedError, match="Captcha incorrecta"):
        harness.fetcher.fetch(_INVOICE, 2026, 11, 12)

    harness.fetcher.close()
    assert harness.session.opened == 3


def test_another_failure_is_not_retried() -> None:
    harness = _Harness(
        [JobFailedError(ErrorCode.SRI_UNAVAILABLE, "El portal respondió: otra cosa")]
    )
    harness.fetcher.open()

    with pytest.raises(JobFailedError):
        harness.fetcher.fetch(_INVOICE, 2026, 11, 12)

    assert harness.session.opened == 1
    assert harness.sleeps == []


def test_a_cancellation_during_the_wait_stops_without_logging_in_again() -> None:
    cancel = Event()
    harness = _Harness([_REJECTED, b"no se pide"], cancel=cancel)
    harness.fetcher.open()
    harness.fetcher._sleep = lambda _seconds: cancel.set()  # noqa: SLF001

    assert harness.fetcher.fetch(_INVOICE, 2026, 11, 12) == b""

    assert harness.session.opened == 1
    assert harness.calls == [(11, 12)]


def test_a_login_failure_when_logging_in_again_is_reported_as_it_is() -> None:
    harness = _Harness([_REJECTED], fail_on_open=2)
    harness.fetcher.open()

    with pytest.raises(JobFailedError) as error:
        harness.fetcher.fetch(_INVOICE, 2026, 11, 12)

    assert error.value.code is ErrorCode.SRI_CREDENTIALS_REJECTED


def test_a_login_failure_when_opening_leaves_nothing_open() -> None:
    harness = _Harness([], fail_on_open=1)

    with pytest.raises(JobFailedError):
        harness.fetcher.open()

    harness.fetcher.close()
    assert harness.session.closed == 0


def test_the_enabled_type_check_goes_to_the_current_fetcher() -> None:
    harness = _Harness([])
    harness.fetcher.open()

    harness.fetcher.ensure_enabled(_INVOICE)
    with pytest.raises(JobFailedError):
        harness.fetcher.ensure_enabled(VoucherType.CREDIT_NOTE)
