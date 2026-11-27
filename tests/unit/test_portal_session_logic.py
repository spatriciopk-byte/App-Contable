"""Pruebas unitarias de la sesión del portal: reutilización, login de un solo intento y cierre."""

import hashlib
import json
from collections.abc import Iterator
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
from sri_descargas.infrastructure.sri_portal.playwright_portal_session import (
    PlaywrightPortalSession,
    browser_preferences,
    profile_folder_name,
)
from sri_descargas.infrastructure.sri_portal.portal_login import ensure_logged_in

_RUC = "1790012345001"
_PASSWORD = "Cl4ve-F1ctic1a"  # pragma: allowlist secret
_CREDENTIALS = PortalCredentials(_RUC, _PASSWORD)
_LOGIN_SELECTORS = (
    *portal.LOGIN_USER_SELECTORS,
    *portal.LOGIN_PASSWORD_SELECTORS,
    *portal.LOGIN_SUBMIT_SELECTORS,
)


class FakePage:
    """Página simulada: sabe si el login está visible y registra lo que se hace con ella."""

    def __init__(self, login_form: bool, rejects: bool = False) -> None:
        """Define si el portal muestra el formulario de login y si rechazará las credenciales."""
        self.login_form = login_form
        self.rejects = rejects
        self.visited: list[str] = []
        self.filled: list[tuple[str, str]] = []
        self.clicks: list[str] = []

    def goto(self, url: str, *, timeout: float = 0) -> object:
        self.visited.append(url)
        return None

    def wait_for_selector(
        self, selector: str, *, state: Literal["visible"] = "visible", timeout: float = 0
    ) -> object:
        if selector in _LOGIN_SELECTORS and self.login_form:
            return None
        raise PlaywrightTimeoutError("no visible")

    def fill(self, selector: str, value: str) -> None:
        self.filled.append((selector, value))

    def click(self, selector: str) -> None:
        self.clicks.append(selector)
        if not self.rejects:
            self.login_form = False

    def wait_for_load_state(
        self, state: Literal["networkidle"] = "networkidle", *, timeout: float = 0
    ) -> None:
        return None


def test_a_valid_saved_session_is_reused_without_typing_credentials() -> None:
    page = FakePage(login_form=False)

    reused = ensure_logged_in(page, _CREDENTIALS)

    assert reused is True
    assert page.visited == [portal.RECEIVED_VOUCHERS_URL]
    assert page.filled == []
    assert page.clicks == []


def test_without_a_saved_session_it_logs_in_once_with_the_credentials() -> None:
    page = FakePage(login_form=True)

    reused = ensure_logged_in(page, _CREDENTIALS)

    assert reused is False
    assert [value for _, value in page.filled] == [_RUC, _PASSWORD]
    assert len(page.clicks) == 1
    assert page.visited[-1] == portal.RECEIVED_VOUCHERS_URL


def test_rejected_credentials_fail_with_one_attempt_and_a_spanish_message() -> None:
    page = FakePage(login_form=True, rejects=True)

    with pytest.raises(JobFailedError) as error:
        ensure_logged_in(page, _CREDENTIALS)

    assert error.value.code is ErrorCode.SRI_CREDENTIALS_REJECTED
    assert "rechaz" in error.value.message.lower()
    assert len(page.clicks) == 1
    assert len(page.filled) == 2


def test_the_rejection_message_never_has_the_password_or_the_full_identification() -> None:
    page = FakePage(login_form=True, rejects=True)

    with pytest.raises(JobFailedError) as error:
        ensure_logged_in(page, _CREDENTIALS)

    assert _PASSWORD not in error.value.message
    assert _RUC not in error.value.message


def test_every_step_is_recorded_without_the_password() -> None:
    steps: list[tuple[int, str, AuditStatus, str]] = []
    page = FakePage(login_form=True)

    ensure_logged_in(page, _CREDENTIALS, lambda *step: steps.append(step))

    assert [name for _, name, _, _ in steps] == ["sesion-guardada", "login", "login"]
    assert all(_PASSWORD not in detail for *_, detail in steps)


def test_the_rejection_is_recorded_as_an_error_step() -> None:
    steps: list[tuple[int, str, AuditStatus, str]] = []
    page = FakePage(login_form=True, rejects=True)

    with pytest.raises(JobFailedError):
        ensure_logged_in(page, _CREDENTIALS, lambda *step: steps.append(step))

    assert steps[-1][2] is AuditStatus.ERROR


def test_the_profile_folder_is_stable_per_identification_and_hides_it() -> None:
    name = profile_folder_name(_RUC)

    assert name == profile_folder_name(_RUC)
    assert name != profile_folder_name("1710034065")
    assert _RUC not in name
    assert name == hashlib.sha256(_RUC.encode()).hexdigest()[:16]


def test_the_browser_profile_disables_the_password_manager_and_autofill() -> None:
    preferences = browser_preferences()

    assert preferences["credentials_enable_service"] is False
    assert preferences["profile"] == {"password_manager_enabled": False}
    assert preferences["autofill"] == {"profile_enabled": False, "credit_card_enabled": False}
    assert json.dumps(preferences)


class _Closing:
    """Fábrica de navegador de prueba: entrega una página y registra su cierre."""

    def __init__(self, page: FakePage) -> None:
        self.page = page
        self.closed = False
        self.profile: Path | None = None

    @contextmanager
    def __call__(self, profile: Path) -> Iterator[FakePage]:
        self.profile = profile
        try:
            yield self.page
        finally:
            self.closed = True


class _Reporter:
    """Reportero de prueba que no hace nada."""

    def report(self, progress: Progress) -> None:
        return None

    def awaiting_captcha(self) -> None:
        return None

    def captcha_resolved(self) -> None:
        return None


def test_the_browser_closes_when_the_work_ends(tmp_path: Path) -> None:
    browser = _Closing(FakePage(login_form=False))
    session = PlaywrightPortalSession(tmp_path, browser_factory=browser)

    with session.open(_CREDENTIALS, _Reporter()) as page:
        assert page is browser.page
        assert not browser.closed

    assert browser.closed
    assert browser.profile == tmp_path / profile_folder_name(_RUC)


def test_the_browser_closes_when_login_is_rejected(tmp_path: Path) -> None:
    browser = _Closing(FakePage(login_form=True, rejects=True))
    session = PlaywrightPortalSession(tmp_path, browser_factory=browser)

    with pytest.raises(JobFailedError), session.open(_CREDENTIALS, _Reporter()):
        pass

    assert browser.closed


def test_the_browser_closes_when_the_work_is_cancelled(tmp_path: Path) -> None:
    browser = _Closing(FakePage(login_form=False))
    session = PlaywrightPortalSession(tmp_path, browser_factory=browser)

    with pytest.raises(KeyboardInterrupt), session.open(_CREDENTIALS, _Reporter()):
        raise KeyboardInterrupt

    assert browser.closed


def test_the_previous_profile_is_deleted_so_the_work_starts_with_a_new_one(
    tmp_path: Path,
) -> None:
    old_profile = tmp_path / profile_folder_name(_RUC)
    (old_profile / "Default").mkdir(parents=True)
    (old_profile / "Default" / "Cookies").write_text("sesion vieja", encoding="utf-8")
    seen: list[bool] = []

    @contextmanager
    def factory(profile: Path) -> Iterator[FakePage]:
        seen.append((profile / "Default" / "Cookies").exists())
        yield FakePage(login_form=False)

    session = PlaywrightPortalSession(tmp_path, browser_factory=factory)

    with session.open(_CREDENTIALS, _Reporter()):
        pass

    assert seen == [False]


def test_the_profile_is_deleted_when_the_work_ends_and_when_it_fails(tmp_path: Path) -> None:
    profile = tmp_path / profile_folder_name(_RUC)

    @contextmanager
    def factory(path: Path) -> Iterator[FakePage]:
        (path / "Default").mkdir(parents=True)
        yield FakePage(login_form=True, rejects=True)

    with (
        pytest.raises(JobFailedError),
        PlaywrightPortalSession(tmp_path, browser_factory=factory).open(_CREDENTIALS, _Reporter()),
    ):
        pass

    assert not profile.exists()


def test_a_profile_that_cannot_be_deleted_fails_the_job_with_a_storage_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / profile_folder_name(_RUC)).mkdir()

    def locked(*_args: object, **_kwargs: object) -> None:
        raise PermissionError("en uso")

    monkeypatch.setattr("shutil.rmtree", locked)
    browser = _Closing(FakePage(login_form=False))
    session = PlaywrightPortalSession(tmp_path, browser_factory=browser)

    with pytest.raises(JobFailedError) as error, session.open(_CREDENTIALS, _Reporter()):
        pass

    assert error.value.code is ErrorCode.STORAGE_ERROR
    assert browser.profile is None
