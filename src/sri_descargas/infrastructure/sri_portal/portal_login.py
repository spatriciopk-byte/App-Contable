"""Decisiones del inicio de sesión en el portal: sesión guardada vigente o un solo intento de login.

Trabaja contra el protocolo ``LoginPage`` (la ``Page`` de Playwright lo cumple), así que las
decisiones se prueban con una página simulada. Nunca reintenta un login rechazado, para no bloquear
la cuenta del cliente, y nada de lo que registra incluye la clave del SRI.
"""

from collections.abc import Callable, Sequence
from typing import Literal, NoReturn, Protocol

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.identification import mask_identification
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.portal_credentials import PortalCredentials
from sri_descargas.infrastructure.sri_portal import portal_selectors as portal

# Registra un paso de la sesión en la bitácora: número, nombre, estado y detalle
StepRecorder = Callable[[int, str, AuditStatus, str], object]

_FORM_WAIT_MS = 8_000
_FIELD_WAIT_MS = 4_000
_REJECTION_WAIT_MS = 3_000
_LOAD_WAIT_MS = 60_000
_SAVED_SESSION_STEP = (1, "sesion-guardada")
_LOGIN_STEP = (2, "login")


class LoginPage(Protocol):
    """Lo mínimo que el inicio de sesión necesita de la página del navegador."""

    def goto(self, url: str, *, timeout: float = ...) -> object:
        """Navega a la dirección."""
        ...

    def wait_for_selector(
        self, selector: str, *, state: Literal["visible"] = ..., timeout: float = ...
    ) -> object:
        """Espera a que el selector esté visible; lanza ``TimeoutError`` si no aparece."""
        ...

    def fill(self, selector: str, value: str) -> None:
        """Escribe el valor en el campo."""
        ...

    def click(self, selector: str) -> None:
        """Pulsa el elemento."""
        ...

    def wait_for_load_state(
        self, state: Literal["networkidle"] = ..., *, timeout: float = ...
    ) -> None:
        """Espera a que la página termine de cargar."""
        ...


def first_visible(page: LoginPage, candidates: Sequence[str], wait_ms: float) -> str | None:
    """Devuelve el primer selector visible de la lista, o ``None`` si ninguno aparece a tiempo."""
    for selector in candidates:
        try:
            page.wait_for_selector(selector, state="visible", timeout=wait_ms)
        except PlaywrightTimeoutError:
            continue
        return selector
    return None


def ensure_logged_in(
    page: LoginPage, credentials: PortalCredentials, record: StepRecorder | None = None
) -> bool:
    """Deja la página autenticada en «Comprobantes electrónicos recibidos».

    Abre la consulta: si no aparece el formulario de inicio de sesión, la sesión guardada sigue
    vigente y se reutiliza. Si aparece, inicia sesión **una sola vez**.

    Args:
        page: Página del navegador.
        credentials: Identificación y clave del cliente.
        record: Registra cada paso en la bitácora, sin la clave; opcional.

    Returns:
        ``True`` si se reutilizó la sesión guardada, ``False`` si hizo falta iniciar sesión.

    Raises:
        JobFailedError: ``SRI_CREDENTIALS_REJECTED`` si el portal rechaza el login.
    """
    notify: StepRecorder = record or (lambda *_: None)
    number, name = _SAVED_SESSION_STEP
    page.goto(portal.RECEIVED_VOUCHERS_URL, timeout=_LOAD_WAIT_MS)
    user_selector = first_visible(page, portal.LOGIN_USER_SELECTORS, _FORM_WAIT_MS)
    if user_selector is None:
        notify(number, name, AuditStatus.OK, "Sesión guardada vigente; se reutiliza.")
        return True
    notify(number, name, AuditStatus.OK, "No hay sesión guardada; se inicia sesión.")
    _log_in_once(page, credentials, user_selector, notify)
    page.goto(portal.RECEIVED_VOUCHERS_URL, timeout=_LOAD_WAIT_MS)
    return False


def _log_in_once(
    page: LoginPage, credentials: PortalCredentials, user_selector: str, notify: StepRecorder
) -> None:
    """Escribe las credenciales, envía el formulario una sola vez y detecta el rechazo."""
    number, name = _LOGIN_STEP
    password_selector = first_visible(page, portal.LOGIN_PASSWORD_SELECTORS, _FIELD_WAIT_MS)
    submit_selector = first_visible(page, portal.LOGIN_SUBMIT_SELECTORS, _FIELD_WAIT_MS)
    if password_selector is None or submit_selector is None:
        _reject(notify, "No se reconoció el formulario de inicio de sesión.", credentials)
    notify(number, name, AuditStatus.OK, "Iniciando sesión (un solo intento).")
    page.fill(user_selector, credentials.identification)
    page.fill(password_selector, credentials.password)
    page.click(submit_selector)
    page.wait_for_load_state("networkidle", timeout=_LOAD_WAIT_MS)
    if first_visible(page, portal.LOGIN_PASSWORD_SELECTORS, _REJECTION_WAIT_MS) is not None:
        _reject(
            notify, "El portal siguió mostrando el formulario de inicio de sesión.", credentials
        )
    notify(number, name, AuditStatus.OK, "Sesión iniciada.")


def _reject(notify: StepRecorder, reason: str, credentials: PortalCredentials) -> NoReturn:
    """Registra el rechazo como error y termina el trabajo sin reintentar."""
    number, name = _LOGIN_STEP
    notify(number, name, AuditStatus.ERROR, reason)
    masked = mask_identification(credentials.identification)
    raise JobFailedError(
        ErrorCode.SRI_CREDENTIALS_REJECTED,
        f"El SRI rechazó la identificación {masked} o la clave. Se hizo un solo intento para no "
        "bloquear la cuenta; verifique los datos e inténtelo de nuevo.",
    )
