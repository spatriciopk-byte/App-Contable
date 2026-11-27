"""Listado de «Comprobantes electrónicos recibidos» con Playwright sobre la sesión del portal.

Aplica año, mes, día y tipo (reutiliza el formulario abierto mientras la consulta anterior no dejó
avisos, para no recargar la página en cada día), pulsa «Consultar» (reCAPTCHA invisible), espera
el captcha si aparece y descarga el reporte ``.txt``. El valor del selector del tipo sale del
registro, sin ramas por tipo.
Un mes sin comprobantes («No existen datos…») se devuelve como listado vacío; cualquier otro
aviso del portal (p. ej. «Captcha incorrecta») termina el trabajo con el texto literal del SRI.
Las decisiones se prueban con una página
simulada (``ListingPage``); ``PlaywrightListingPage`` adapta la página real y se verifica a mano.
"""

import contextlib
import tempfile
from pathlib import Path
from typing import Literal, NoReturn, Protocol

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.job_errors import CaptchaRejectedError, JobFailedError
from sri_descargas.infrastructure.sri_portal import portal_selectors as portal
from sri_descargas.infrastructure.sri_portal.captcha_waiter import CaptchaWaiter
from sri_descargas.infrastructure.sri_portal.portal_login import (
    LoginPage,
    StepRecorder,
    first_visible,
)
from sri_descargas.infrastructure.sri_portal.portal_voucher_types import PortalVoucherTypeRegistry

_WHOLE_MONTH_OPTION = "0"
_NO_DATA_MESSAGE = "no existen datos"
_CAPTCHA_REJECTED_TEXT = "captcha"
_FORM_WAIT_MS = 60_000
_SETTLE_WAIT_MS = 60_000
_DOWNLOAD_LINK_WAIT_MS = 3_000
_DOWNLOAD_WAIT_MS = 60_000
_LISTING_STEP_NUMBER = 4
_AJAX_PAUSE_MS = 500
_NOTICE_WAIT_MS = 2_000


class ListingPage(LoginPage, Protocol):
    """Lo que el listado necesita de la página: seleccionar opciones y descargar el reporte."""

    def select_option(self, selector: str, value: str) -> None:
        """Elige una opción de un selector y espera a que terminen las recargas parciales."""
        ...

    def download(self, selector: str, *, timeout: float = ...) -> bytes:
        """Pulsa el enlace y devuelve los bytes del archivo descargado."""
        ...

    def visible_texts(self, selector: str) -> list[str]:
        """Devuelve los textos visibles de los elementos que coinciden con el selector."""
        ...


def day_option(day: int | None) -> str:
    """Valor del selector de día: ``0`` («Todos») para el mes completo."""
    return _WHOLE_MONTH_OPTION if day is None else str(day)


class PlaywrightListingFetcher:
    """Implementa ``ListingFetcher`` sobre la página autenticada de un trabajo."""

    def __init__(
        self,
        page: ListingPage,
        registry: PortalVoucherTypeRegistry,
        captcha_waiter: CaptchaWaiter,
        reporter: ProgressReporter,
        record: StepRecorder | None = None,
    ) -> None:
        """Recibe la página abierta por la sesión y sus colaboradores.

        Args:
            page: Página autenticada que entrega ``PortalSession``.
            registry: Registro de tipos habilitados y su valor del selector del portal.
            captcha_waiter: Espera el captcha si aparece al consultar.
            reporter: Canal para avisar el captcha al trabajo.
            record: Registra cada paso en la bitácora, con capturas solo en los errores.
        """
        self._page = page
        self._registry = registry
        self._captcha = captcha_waiter
        self._reporter = reporter
        self._record = record
        # El formulario se reutiliza entre consultas mientras la anterior terminó sin avisos
        self._form_ready = False

    def ensure_enabled(self, voucher_type: VoucherType) -> None:
        """Comprueba que el tipo esté habilitado, sin tocar el portal."""
        self._registry.ensure_enabled(voucher_type)

    def fetch(self, voucher_type: VoucherType, year: int, month: int, day: int | None) -> bytes:
        """Consulta el portal y devuelve el listado del mes; vacío si no hay comprobantes."""
        portal_type = self._registry.portal_code_for(voucher_type)
        step = f"listado-{voucher_type.value}-{year}-{month:02d}"
        if day is not None:
            step += f"-{day:02d}"
        page = self._page
        self._notify(step, AuditStatus.START, "Consultando el listado.")
        if not self._form_ready:
            page.goto(portal.RECEIVED_VOUCHERS_URL, timeout=_FORM_WAIT_MS)
        self._form_ready = False
        try:
            page.wait_for_selector(portal.YEAR_SELECTOR, state="visible", timeout=_FORM_WAIT_MS)
        except PlaywrightTimeoutError:
            self._fail(step, "El portal no mostró la consulta de comprobantes recibidos.")
        # El orden importa: año y mes recargan la lista de días
        page.select_option(portal.YEAR_SELECTOR, str(year))
        page.select_option(portal.MONTH_SELECTOR, str(month))
        page.select_option(portal.DAY_SELECTOR, day_option(day))
        page.select_option(portal.VOUCHER_TYPE_SELECTOR, portal_type)
        page.click(portal.SEARCH_BUTTON_SELECTOR)
        # El portal puede seguir cargando: si el tiempo vence, el enlace de descarga decide
        with contextlib.suppress(PlaywrightTimeoutError):
            page.wait_for_load_state("networkidle", timeout=_SETTLE_WAIT_MS)
        self._captcha.wait_if_present(page, self._reporter)
        # El enlace de descarga siempre está visible: el aviso del portal dice si hay datos
        if self._read_notices(step, _NOTICE_WAIT_MS):
            return b""
        if first_visible(page, (portal.DOWNLOAD_LINK_SELECTOR,), _DOWNLOAD_LINK_WAIT_MS) is None:
            self._notify(step, AuditStatus.OK, "Sin comprobantes en el período consultado.")
            return b""
        try:
            content = page.download(portal.DOWNLOAD_LINK_SELECTOR, timeout=_DOWNLOAD_WAIT_MS)
        except PlaywrightTimeoutError:
            if self._read_notices(step, 0):
                return b""
            self._fail(step, "El portal no entregó el archivo de la descarga del listado.")
        self._form_ready = True
        self._notify(step, AuditStatus.OK, f"Listado descargado ({len(content)} bytes).")
        return content

    def _read_notices(self, step: str, wait_ms: float) -> bool:
        """Lee los avisos del portal: ``True`` si dice «sin datos»; otro aviso termina el trabajo.

        Args:
            step: Paso de la bitácora al que se asocia el resultado.
            wait_ms: Tiempo máximo para esperar a que aparezca un aviso; 0 solo mira lo visible.

        Returns:
            ``True`` si el SRI informó que no hay datos; ``False`` si no hay avisos.

        Raises:
            JobFailedError: Con el texto literal del SRI si el aviso es otro (p. ej. captcha).
        """
        if wait_ms:
            first_visible(self._page, (portal.MESSAGE_TEXT_SELECTOR,), wait_ms)
        texts = [
            " ".join(text.split())
            for text in self._page.visible_texts(portal.MESSAGE_TEXT_SELECTOR)
        ]
        texts = [text for text in texts if text]
        others = [text for text in texts if _NO_DATA_MESSAGE not in text.lower()]
        if others:
            message = "El portal respondió: " + " | ".join(others)
            if any(_CAPTCHA_REJECTED_TEXT in text.lower() for text in others):
                self._notify(step, AuditStatus.ERROR, message)
                raise CaptchaRejectedError(ErrorCode.SRI_UNAVAILABLE, message)
            self._fail(step, message)
        if texts:
            self._notify(step, AuditStatus.OK, "El SRI informa: no existen datos en el período.")
        return bool(texts)

    def _notify(self, step: str, status: AuditStatus, detail: str) -> None:
        """Registra un paso del listado en la bitácora, si hay una."""
        if self._record is not None:
            self._record(_LISTING_STEP_NUMBER, step, status, detail)

    def _fail(self, step: str, message: str) -> NoReturn:
        """Registra el error (que genera la captura) y termina el trabajo."""
        self._notify(step, AuditStatus.ERROR, message)
        raise JobFailedError(ErrorCode.SRI_UNAVAILABLE, message)


class PlaywrightListingPage:
    """Adapta la ``Page`` de Playwright a ``ListingPage``; se verifica a mano con el portal real."""

    def __init__(self, page: Page) -> None:
        """Recibe la página real del navegador."""
        self._page = page

    def goto(self, url: str, *, timeout: float = 0) -> object:
        """Navega a la dirección."""
        return self._page.goto(url, timeout=timeout)

    def wait_for_selector(
        self, selector: str, *, state: Literal["visible"] = "visible", timeout: float = 0
    ) -> object:
        """Espera a que el selector esté visible."""
        return self._page.wait_for_selector(selector, state=state, timeout=timeout)

    def fill(self, selector: str, value: str) -> None:
        """Escribe el valor en el campo."""
        self._page.fill(selector, value)

    def click(self, selector: str) -> None:
        """Pulsa el elemento."""
        self._page.click(selector)

    def wait_for_load_state(
        self, state: Literal["networkidle"] = "networkidle", *, timeout: float = 0
    ) -> None:
        """Espera a que la página termine de cargar."""
        self._page.wait_for_load_state(state, timeout=timeout)

    def select_option(self, selector: str, value: str) -> None:
        """Elige la opción y espera las recargas parciales (AJAX) de la página."""
        self._page.select_option(selector, value)
        self._page.wait_for_load_state("networkidle", timeout=30_000)
        self._page.wait_for_timeout(_AJAX_PAUSE_MS)

    def visible_texts(self, selector: str) -> list[str]:
        """Devuelve los textos visibles de los elementos que coinciden con el selector."""
        return [
            element.inner_text()
            for element in self._page.locator(selector).all()
            if element.is_visible()
        ]

    def download(self, selector: str, *, timeout: float = 0) -> bytes:
        """Pulsa el enlace de descarga y devuelve los bytes del archivo recibido."""
        with self._page.expect_download(timeout=timeout) as pending:
            self._page.click(selector)
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "listado.txt"
            pending.value.save_as(target)
            return target.read_bytes()
