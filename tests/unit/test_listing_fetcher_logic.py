"""Pruebas unitarias del listado del portal: decisiones con una página simulada."""

from typing import Literal

import pytest
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from sri_descargas.domain.audit_event import AuditEvent  # noqa: F401
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.job_errors import CaptchaRejectedError, JobFailedError
from sri_descargas.domain.job_models import Progress
from sri_descargas.domain.voucher_type_errors import VoucherTypeNotEnabledError
from sri_descargas.infrastructure.sri_portal import portal_selectors as portal
from sri_descargas.infrastructure.sri_portal.captcha_waiter import CaptchaWaiter
from sri_descargas.infrastructure.sri_portal.playwright_listing_fetcher import (
    PlaywrightListingFetcher,
    day_option,
)
from sri_descargas.infrastructure.sri_portal.portal_voucher_types import (
    PORTAL_VOUCHER_TYPES,
    PortalVoucherTypeRegistry,
    default_registry,
)
from tests.unit.job_fakes import FixedClock

_LISTING = "RUC_EMISOR\tCLAVE_ACCESO\r\n9999999999001\t123".encode("latin-1")
_Step = tuple[int, str, AuditStatus, str]


class FakeListingPage:
    """Página simulada de «Comprobantes electrónicos recibidos»."""

    def __init__(
        self,
        form: bool = True,
        download_link: bool = True,
        download_fails: bool = False,
        captcha_checks: list[bool] | None = None,
        messages: list[str] | None = None,
    ) -> None:
        """Define qué muestra el portal."""
        self.form = form
        self.download_link = download_link
        self.download_fails = download_fails
        self.captcha_checks = captcha_checks or []
        self.messages = messages or []
        self.actions: list[tuple[str, str]] = []

    def goto(self, url: str, *, timeout: float = 0) -> object:
        self.actions.append(("goto", url))
        return None

    def wait_for_selector(
        self, selector: str, *, state: Literal["visible"] = "visible", timeout: float = 0
    ) -> object:
        if selector == portal.YEAR_SELECTOR and self.form:
            return None
        if selector == portal.DOWNLOAD_LINK_SELECTOR and self.download_link:
            return None
        if selector == portal.MESSAGE_TEXT_SELECTOR and self.messages:
            return None
        if (
            selector == portal.CAPTCHA_SELECTORS[0]
            and self.captcha_checks
            and self.captcha_checks.pop(0)
        ):
            return None
        raise PlaywrightTimeoutError("no visible")

    def fill(self, selector: str, value: str) -> None:
        raise AssertionError("el listado no escribe campos de texto")

    def click(self, selector: str) -> None:
        self.actions.append(("click", selector))

    def wait_for_load_state(
        self, state: Literal["networkidle"] = "networkidle", *, timeout: float = 0
    ) -> None:
        return None

    def select_option(self, selector: str, value: str) -> None:
        self.actions.append(("select", f"{selector}={value}"))

    def visible_texts(self, selector: str) -> list[str]:
        return self.messages if selector == portal.MESSAGE_TEXT_SELECTOR else []

    def download(self, selector: str, *, timeout: float = 0) -> bytes:
        self.actions.append(("download", selector))
        if self.download_fails:
            raise PlaywrightTimeoutError("sin descarga")
        return _LISTING


class Reporter:
    """Reportero que anota los avisos de captcha."""

    def __init__(self) -> None:
        """Empieza sin eventos."""
        self.events: list[str] = []

    def report(self, progress: Progress) -> None:
        return None

    def awaiting_captcha(self) -> None:
        self.events.append("awaiting")

    def captcha_resolved(self) -> None:
        self.events.append("resolved")


def _fetcher(
    page: FakeListingPage,
    registry: PortalVoucherTypeRegistry | None = None,
    steps: list[_Step] | None = None,
    reporter: Reporter | None = None,
    timeout_seconds: float = 300,
) -> PlaywrightListingFetcher:
    clock = FixedClock()
    waiter = CaptchaWaiter(
        clock,
        sleep=lambda seconds: clock.advance(int(seconds)),
        timeout_seconds=timeout_seconds,
    )
    return PlaywrightListingFetcher(
        page,
        registry or default_registry(),
        waiter,
        reporter or Reporter(),
        record=(lambda *step: steps.append(step)) if steps is not None else None,
    )


def test_the_whole_month_is_asked_with_day_zero_and_the_options_are_selected_in_order() -> None:
    page = FakeListingPage()

    content = _fetcher(page).fetch(VoucherType.INVOICE, 2026, 10, None)

    assert content == _LISTING
    assert page.actions == [
        ("goto", portal.RECEIVED_VOUCHERS_URL),
        ("select", f"{portal.YEAR_SELECTOR}=2026"),
        ("select", f"{portal.MONTH_SELECTOR}=10"),
        ("select", f"{portal.DAY_SELECTOR}=0"),
        ("select", f"{portal.VOUCHER_TYPE_SELECTOR}=1"),
        ("click", portal.SEARCH_BUTTON_SELECTOR),
        ("download", portal.DOWNLOAD_LINK_SELECTOR),
    ]


def test_a_specific_day_is_selected_when_requested() -> None:
    page = FakeListingPage()

    _fetcher(page).fetch(VoucherType.INVOICE, 2026, 10, 7)

    assert ("select", f"{portal.DAY_SELECTOR}=7") in page.actions


def test_the_day_option_is_zero_for_the_whole_month() -> None:
    assert day_option(None) == "0"
    assert day_option(15) == "15"


def test_the_type_selector_value_comes_from_the_registry_without_branches_by_type() -> None:
    registry = PortalVoucherTypeRegistry(
        PORTAL_VOUCHER_TYPES, enabled={VoucherType.INVOICE, VoucherType.CREDIT_NOTE}
    )
    page = FakeListingPage()

    _fetcher(page, registry).fetch(VoucherType.CREDIT_NOTE, 2026, 10, None)

    assert ("select", f"{portal.VOUCHER_TYPE_SELECTOR}=3") in page.actions


def test_a_type_that_is_not_enabled_is_rejected_without_touching_the_portal() -> None:
    page = FakeListingPage()

    with pytest.raises(VoucherTypeNotEnabledError):
        _fetcher(page).fetch(VoucherType.CREDIT_NOTE, 2026, 10, None)

    assert page.actions == []


def test_ensure_enabled_checks_the_registry_without_a_page() -> None:
    fetcher = _fetcher(FakeListingPage())

    fetcher.ensure_enabled(VoucherType.INVOICE)
    with pytest.raises(VoucherTypeNotEnabledError):
        fetcher.ensure_enabled(VoucherType.WITHHOLDING)


def test_without_a_download_link_the_listing_is_empty_and_is_not_an_error() -> None:
    page = FakeListingPage(download_link=False)

    content = _fetcher(page).fetch(VoucherType.INVOICE, 2026, 10, None)

    assert content == b""
    assert ("download", portal.DOWNLOAD_LINK_SELECTOR) not in page.actions


def test_the_query_form_is_reused_while_the_previous_query_left_no_notices() -> None:
    page = FakeListingPage()
    fetcher = _fetcher(page)

    fetcher.fetch(VoucherType.INVOICE, 2026, 11, 1)
    fetcher.fetch(VoucherType.INVOICE, 2026, 11, 2)

    assert [action for action in page.actions if action[0] == "goto"] == [
        ("goto", portal.RECEIVED_VOUCHERS_URL)
    ]


def test_the_form_is_reloaded_after_a_query_that_left_a_notice() -> None:
    page = FakeListingPage(messages=["No existen datos para los parámetros ingresados"])
    fetcher = _fetcher(page)

    fetcher.fetch(VoucherType.INVOICE, 2026, 11, 3)
    fetcher.fetch(VoucherType.INVOICE, 2026, 11, 5)

    assert len([action for action in page.actions if action[0] == "goto"]) == 2


def test_the_portal_no_data_notice_is_an_empty_listing_and_is_not_downloaded() -> None:
    # El enlace «Descargar reporte» sigue visible aunque no haya datos: manda el aviso
    page = FakeListingPage(messages=["No existen datos para los parámetros  ingresados "])

    assert _fetcher(page).fetch(VoucherType.INVOICE, 2026, 10, 3) == b""
    assert ("download", portal.DOWNLOAD_LINK_SELECTOR) not in page.actions


def test_a_portal_notice_like_captcha_incorrecta_fails_the_job_with_the_literal_text() -> None:
    page = FakeListingPage(messages=["Captcha incorrecta"])
    steps: list[_Step] = []

    with pytest.raises(JobFailedError) as error:
        _fetcher(page, steps=steps).fetch(VoucherType.INVOICE, 2026, 10, None)

    assert isinstance(error.value, CaptchaRejectedError)
    assert "Captcha incorrecta" in str(error.value)
    assert steps[-1][2] is AuditStatus.ERROR
    assert "Captcha incorrecta" in steps[-1][3]


def test_a_visible_captcha_is_waited_for_and_then_the_listing_is_downloaded() -> None:
    page = FakeListingPage(captcha_checks=[True, True, False])
    reporter = Reporter()

    content = _fetcher(page, reporter=reporter).fetch(VoucherType.INVOICE, 2026, 10, None)

    assert content == _LISTING
    assert reporter.events == ["awaiting", "resolved"]


def test_an_unsolved_captcha_fails_the_job_with_captcha_timeout() -> None:
    page = FakeListingPage(captcha_checks=[True] * 1000)

    with pytest.raises(JobFailedError) as error:
        _fetcher(page, timeout_seconds=10).fetch(VoucherType.INVOICE, 2026, 10, None)

    assert error.value.code is ErrorCode.CAPTCHA_TIMEOUT
    assert ("download", portal.DOWNLOAD_LINK_SELECTOR) not in page.actions


def test_when_the_query_form_does_not_appear_the_job_fails_and_the_error_is_recorded() -> None:
    steps: list[_Step] = []
    page = FakeListingPage(form=False)

    with pytest.raises(JobFailedError) as error:
        _fetcher(page, steps=steps).fetch(VoucherType.INVOICE, 2026, 10, None)

    assert error.value.code is ErrorCode.SRI_UNAVAILABLE
    assert steps[-1][2] is AuditStatus.ERROR
    assert all(action[0] != "select" for action in page.actions)


def test_when_the_download_fails_the_job_fails_and_the_error_is_recorded() -> None:
    steps: list[_Step] = []
    page = FakeListingPage(download_fails=True)

    with pytest.raises(JobFailedError) as error:
        _fetcher(page, steps=steps).fetch(VoucherType.INVOICE, 2026, 10, None)

    assert error.value.code is ErrorCode.SRI_UNAVAILABLE
    assert "descarga" in error.value.message.lower()
    assert steps[-1][2] is AuditStatus.ERROR


def test_a_successful_listing_records_its_steps_and_no_error() -> None:
    steps: list[_Step] = []

    _fetcher(FakeListingPage(), steps=steps).fetch(VoucherType.INVOICE, 2026, 10, None)

    assert steps
    assert all(status is not AuditStatus.ERROR for _, _, status, _ in steps)
    assert all(name == "listado-01-2026-10" for _, name, _, _ in steps)


def test_an_empty_month_is_recorded_as_ok() -> None:
    steps: list[_Step] = []

    _fetcher(FakeListingPage(download_link=False), steps=steps).fetch(
        VoucherType.INVOICE, 2026, 11, None
    )

    assert steps[-1][2] is AuditStatus.OK
    assert "sin comprobantes" in steps[-1][3].lower()


def test_the_step_name_includes_the_day_when_a_single_day_is_requested() -> None:
    steps: list[_Step] = []

    _fetcher(FakeListingPage(), steps=steps).fetch(VoucherType.INVOICE, 2026, 11, 7)

    assert all(name == "listado-01-2026-11-07" for _, name, _, _ in steps)
