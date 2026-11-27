"""Sesión del portal con Playwright y el Edge del sistema, con un perfil nuevo en cada trabajo.

Cada trabajo abre Edge con un perfil recién creado, sin gestor de contraseñas ni autocompletado: el
perfil anterior de la identificación se borra antes de empezar y, de nuevo, al terminar, así que no
queda sesión del portal ni la clave del SRI en disco. Un perfil limpio evita los «Captcha
incorrecta» que provoca un perfil acumulado. Si aparece un captcha, espera a que una persona lo
resuelva. El navegador se cierra siempre al salir del contexto, termine bien, falle o se cancele.
"""

import hashlib
import json
import shutil
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, ExitStack, contextmanager
from pathlib import Path
from typing import Any, cast

from playwright.sync_api import Page, sync_playwright

from sri_descargas.application.ports.job_runner import (
    ProgressReporter,
    StepRecorder,
    StepRecordingReporter,
)
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.portal_credentials import PortalCredentials
from sri_descargas.infrastructure.sri_portal.captcha_waiter import CaptchaWaiter
from sri_descargas.infrastructure.sri_portal.portal_login import (
    LoginPage,
    ensure_logged_in,
)
from sri_descargas.infrastructure.system_clock import SystemClock

_PROFILE_NAME_LENGTH = 16


def profile_folder_name(identification: str) -> str:
    """Nombre estable de la carpeta del perfil de una identificación, sin revelarla."""
    return hashlib.sha256(identification.encode()).hexdigest()[:_PROFILE_NAME_LENGTH]


def browser_preferences() -> dict[str, Any]:
    """Preferencias del perfil de Edge: sin gestor de contraseñas ni autocompletado."""
    return {
        "credentials_enable_service": False,
        "profile": {"password_manager_enabled": False},
        "autofill": {"profile_enabled": False, "credit_card_enabled": False},
    }


def _prepare_profile(profile: Path) -> None:
    """Crea el perfil con las preferencias seguras si todavía no existe."""
    preferences = profile / "Default" / "Preferences"
    if not preferences.exists():
        preferences.parent.mkdir(parents=True, exist_ok=True)
        preferences.write_text(json.dumps(browser_preferences()), encoding="utf-8")


def reset_profile(profile: Path) -> None:
    """Borra el perfil anterior para que el trabajo empiece con uno nuevo.

    Raises:
        JobFailedError: ``STORAGE_ERROR`` si no se puede borrar (p. ej. Edge sigue abierto con él).
    """
    try:
        shutil.rmtree(profile)
    except FileNotFoundError:
        return
    except OSError as error:
        raise JobFailedError(
            ErrorCode.STORAGE_ERROR,
            "No se pudo borrar el perfil anterior del navegador; cierre Edge y vuelva a intentar.",
        ) from error


@contextmanager
def launch_edge(profile: Path) -> Iterator[Page]:
    """Abre Edge con el perfil indicado, entrega su página y cierra el navegador al salir."""
    _prepare_profile(profile)
    with sync_playwright() as playwright:
        context = playwright.chromium.launch_persistent_context(
            str(profile),
            channel="msedge",
            headless=False,
            accept_downloads=True,
            no_viewport=True,
            args=["--start-maximized"],
            # Sin la bandera de automatización: el navegador se comporta como el de una persona
            ignore_default_args=["--enable-automation"],
        )
        try:
            yield context.pages[0] if context.pages else context.new_page()
        finally:
            context.close()


class PlaywrightPortalSession[PageT: LoginPage]:
    """Implementa ``PortalSession`` con un navegador de perfil nuevo en cada trabajo."""

    def __init__(
        self,
        profiles_dir: Path,
        browser_factory: Callable[[Path], AbstractContextManager[PageT]] | None = None,
        step_recorder: StepRecorder | None = None,
        captcha_waiter: CaptchaWaiter | None = None,
        page_hook: Callable[[PageT], AbstractContextManager[object]] | None = None,
    ) -> None:
        """Recibe la carpeta de perfiles y, opcionalmente, el navegador y sus colaboradores.

        Args:
            profiles_dir: Carpeta donde se crea el perfil de Edge de cada trabajo; se borra al
                empezar y al terminar.
            browser_factory: Abre el navegador con un perfil; por defecto, Edge con Playwright.
                Se inyecta para probar la sesión sin abrir un navegador.
            step_recorder: Registra cada paso en la bitácora; si falta, se usa el del reportero del
                trabajo cuando este puede registrar pasos.
            captcha_waiter: Espera el captcha; por defecto, 5 minutos con el reloj del sistema
                que registra sus pasos igual que la sesión.
            page_hook: Contexto que se abre con la página mientras el navegador está abierto; el
                capturador de pantalla de la bitácora lo usa para adjuntar la página.
        """
        self._profiles_dir = profiles_dir
        self._browser_factory = browser_factory or cast(
            "Callable[[Path], AbstractContextManager[PageT]]", launch_edge
        )
        self._record = step_recorder
        self._captcha = captcha_waiter
        self._page_hook = page_hook

    def open(
        self, credentials: PortalCredentials, reporter: ProgressReporter
    ) -> AbstractContextManager[PageT]:
        """Abre el navegador, deja la página autenticada y la cierra al salir del contexto."""
        return self._session(credentials, reporter)

    @contextmanager
    def _session(
        self, credentials: PortalCredentials, reporter: ProgressReporter
    ) -> Iterator[PageT]:
        """Abre un perfil nuevo, inicia sesión y cierra el navegador y borra el perfil al salir."""
        profile = self._profiles_dir / profile_folder_name(credentials.identification)
        reset_profile(profile)
        record = self._record
        if record is None and isinstance(reporter, StepRecordingReporter):
            record = reporter.record_step
        captcha = self._captcha or CaptchaWaiter(SystemClock(), record=record)
        try:
            with ExitStack() as stack:
                page = stack.enter_context(self._browser_factory(profile))
                if self._page_hook is not None:
                    stack.enter_context(self._page_hook(page))
                ensure_logged_in(page, credentials, record)
                captcha.wait_if_present(page, reporter)
                yield page
        finally:
            shutil.rmtree(profile, ignore_errors=True)
