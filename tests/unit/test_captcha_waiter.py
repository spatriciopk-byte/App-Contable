"""Pruebas unitarias de la espera del captcha: resuelto a tiempo, vencido a los 5 minutos."""

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Literal

import pytest
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import Progress
from sri_descargas.domain.portal_credentials import PortalCredentials
from sri_descargas.infrastructure.sri_portal import portal_selectors as portal
from sri_descargas.infrastructure.sri_portal.captcha_waiter import (
    DEFAULT_TIMEOUT_SECONDS,
    CaptchaWaiter,
)
from sri_descargas.infrastructure.sri_portal.playwright_portal_session import (
    PlaywrightPortalSession,
)
from sri_descargas.infrastructure.sri_portal.playwright_screenshot_capturer import (
    PlaywrightScreenshotCapturer,
)
from tests.unit.job_fakes import FixedClock


class SleepingClock:
    """Reloj simulado cuya ``sleep`` hace avanzar el tiempo, sin esperar de verdad."""

    def __init__(self) -> None:
        """Empieza sin esperas hechas."""
        self.clock = FixedClock()
        self.sleeps: list[float] = []

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.clock.advance(int(seconds))


class RecordingReporter:
    """Reportero que anota las llamadas de captcha."""

    def __init__(self) -> None:
        """Empieza sin eventos."""
        self.events: list[str] = []

    def report(self, progress: Progress) -> None:
        self.events.append("report")

    def awaiting_captcha(self) -> None:
        self.events.append("awaiting")

    def captcha_resolved(self) -> None:
        self.events.append("resolved")


def _waiter(
    time: SleepingClock, record: list[tuple[int, str, AuditStatus, str]] | None = None
) -> CaptchaWaiter:
    return CaptchaWaiter(
        time.clock,
        sleep=time.sleep,
        record=(lambda *step: record.append(step)) if record is not None else None,
    )


def test_the_default_limit_is_five_minutes() -> None:
    assert DEFAULT_TIMEOUT_SECONDS == 300


def test_without_a_captcha_nothing_is_reported_or_waited() -> None:
    time, reporter = SleepingClock(), RecordingReporter()

    _waiter(time).wait_until_resolved(lambda: False, reporter)

    assert reporter.events == []
    assert time.sleeps == []


def test_a_captcha_solved_before_the_limit_reports_waiting_and_then_resolved() -> None:
    time, reporter = SleepingClock(), RecordingReporter()
    checks = iter([True, True, True, False])

    _waiter(time).wait_until_resolved(lambda: next(checks), reporter)

    assert reporter.events == ["awaiting", "resolved"]
    assert len(time.sleeps) == 2


def test_a_captcha_solved_just_before_the_limit_does_not_fail() -> None:
    time, reporter = SleepingClock(), RecordingReporter()

    def present() -> bool:
        return (time.clock.now() - start).total_seconds() < 299

    start = time.clock.now()
    _waiter(time).wait_until_resolved(present, reporter)

    assert reporter.events == ["awaiting", "resolved"]


def test_an_unsolved_captcha_fails_with_captcha_timeout_after_five_minutes() -> None:
    time, reporter = SleepingClock(), RecordingReporter()
    start = time.clock.now()

    with pytest.raises(JobFailedError) as error:
        _waiter(time).wait_until_resolved(lambda: True, reporter)

    assert error.value.code is ErrorCode.CAPTCHA_TIMEOUT
    assert "captcha" in error.value.message.lower()
    waited = (time.clock.now() - start).total_seconds()
    assert DEFAULT_TIMEOUT_SECONDS <= waited < DEFAULT_TIMEOUT_SECONDS + 2
    assert reporter.events == ["awaiting"]


def test_the_timeout_is_recorded_as_an_error_event() -> None:
    time, reporter = SleepingClock(), RecordingReporter()
    steps: list[tuple[int, str, AuditStatus, str]] = []

    with pytest.raises(JobFailedError):
        _waiter(time, steps).wait_until_resolved(lambda: True, reporter)

    assert steps[0][2] is AuditStatus.CAPTCHA
    assert steps[-1][1] == "captcha"
    assert steps[-1][2] is AuditStatus.ERROR


def test_the_limit_can_be_changed() -> None:
    time, reporter = SleepingClock(), RecordingReporter()
    waiter = CaptchaWaiter(time.clock, sleep=time.sleep, timeout_seconds=10)

    with pytest.raises(JobFailedError):
        waiter.wait_until_resolved(lambda: True, reporter)

    assert sum(time.sleeps) == 10


class CaptchaPage:
    """Página simulada con un captcha visible mientras ``captcha_visible`` sea verdadero."""

    def __init__(self, captcha_visible: Callable[[], bool], login_form: bool = False) -> None:
        """Recibe cuándo hay captcha y si la sesión necesita login."""
        self.captcha_visible = captcha_visible
        self.login_form = login_form
        self.screenshots: list[str] = []

    def goto(self, url: str, *, timeout: float = 0) -> object:
        return None

    def wait_for_selector(
        self, selector: str, *, state: Literal["visible"] = "visible", timeout: float = 0
    ) -> object:
        if selector in portal.CAPTCHA_SELECTORS and self.captcha_visible():
            return None
        raise PlaywrightTimeoutError("no visible")

    def fill(self, selector: str, value: str) -> None:
        return None

    def click(self, selector: str) -> None:
        return None

    def wait_for_load_state(
        self, state: Literal["networkidle"] = "networkidle", *, timeout: float = 0
    ) -> None:
        return None

    def screenshot(self, *, path: str) -> bytes:
        self.screenshots.append(path)
        Path(path).write_bytes(b"png")
        return b"png"


def _open_browser(page: CaptchaPage, closed: list[bool]) -> Callable[[Path], object]:
    @contextmanager
    def browser(profile: Path) -> Iterator[CaptchaPage]:
        try:
            yield page
        finally:
            closed.append(True)

    return browser


def test_the_session_waits_for_the_captcha_and_closes_the_browser_when_it_expires(
    tmp_path: Path,
) -> None:
    time, reporter, closed = SleepingClock(), RecordingReporter(), []
    page = CaptchaPage(lambda: True)
    session = PlaywrightPortalSession(
        tmp_path,
        browser_factory=_open_browser(page, closed),  # type: ignore[arg-type]
        captcha_waiter=_waiter(time),
    )

    with (
        pytest.raises(JobFailedError) as error,
        session.open(PortalCredentials("1790012345001", "x"), reporter),  # pragma: allowlist secret
    ):
        pass

    assert error.value.code is ErrorCode.CAPTCHA_TIMEOUT
    assert reporter.events == ["awaiting"]
    assert closed == [True]


def test_the_session_continues_when_the_person_solves_the_captcha(tmp_path: Path) -> None:
    time, reporter, closed = SleepingClock(), RecordingReporter(), []
    checks = iter([True, True, False])
    page = CaptchaPage(lambda: next(checks, False))
    session = PlaywrightPortalSession(
        tmp_path,
        browser_factory=_open_browser(page, closed),  # type: ignore[arg-type]
        captcha_waiter=_waiter(time),
    )

    with session.open(
        PortalCredentials("1790012345001", "x"), reporter
    ) as opened:  # pragma: allowlist secret
        assert opened is page

    assert reporter.events == ["awaiting", "resolved"]


def test_the_screenshot_capturer_saves_the_attached_page(tmp_path: Path) -> None:
    capturer = PlaywrightScreenshotCapturer()
    page = CaptchaPage(lambda: False)
    destination = tmp_path / "captura.png"

    with capturer.attached(page):
        capturer.capture(destination)

    assert page.screenshots == [str(destination)]
    assert destination.read_bytes() == b"png"


def test_the_screenshot_capturer_fails_when_no_browser_is_open(tmp_path: Path) -> None:
    capturer = PlaywrightScreenshotCapturer()
    page = CaptchaPage(lambda: False)

    with capturer.attached(page):
        pass

    with pytest.raises(RuntimeError, match="navegador"):
        capturer.capture(tmp_path / "captura.png")


def test_the_session_attaches_its_page_to_the_capturer_while_it_is_open(tmp_path: Path) -> None:
    capturer = PlaywrightScreenshotCapturer()
    page = CaptchaPage(lambda: False)
    session = PlaywrightPortalSession(
        tmp_path,
        browser_factory=_open_browser(page, []),  # type: ignore[arg-type]
        page_hook=capturer.attached,  # type: ignore[arg-type]
    )

    with session.open(
        PortalCredentials("1790012345001", "x"), RecordingReporter()
    ):  # pragma: allowlist secret
        capturer.capture(tmp_path / "durante.png")

    assert page.screenshots == [str(tmp_path / "durante.png")]
    with pytest.raises(RuntimeError):
        capturer.capture(tmp_path / "despues.png")
