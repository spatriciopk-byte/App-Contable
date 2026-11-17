"""Espera del captcha: una persona lo resuelve en la ventana de Edge, con un límite de 5 minutos.

Nunca se usa un servicio de resolución de captcha. Mientras espera, el trabajo queda en
``AWAITING_CAPTCHA``; si el límite vence, el trabajo termina con ``CAPTCHA_TIMEOUT`` y la bitácora
registra el error (con su captura de pantalla).
"""

import time
from collections.abc import Callable

from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.infrastructure.sri_portal import portal_selectors as portal
from sri_descargas.infrastructure.sri_portal.portal_login import (
    LoginPage,
    StepRecorder,
    first_visible,
)

DEFAULT_TIMEOUT_SECONDS = 300.0
_POLL_SECONDS = 1.0
_DETECTION_WAIT_MS = 500
_CAPTCHA_STEP = (3, "captcha")


def captcha_visible(page: LoginPage) -> bool:
    """Indica si el portal muestra el desafío del captcha en este momento."""
    return first_visible(page, portal.CAPTCHA_SELECTORS, _DETECTION_WAIT_MS) is not None


class CaptchaWaiter:
    """Espera a que una persona resuelva el captcha, avisando el estado al trabajo."""

    def __init__(
        self,
        clock: Clock,
        sleep: Callable[[float], None] = time.sleep,
        timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
        poll_seconds: float = _POLL_SECONDS,
        record: StepRecorder | None = None,
    ) -> None:
        """Recibe el reloj y la espera, inyectables para probar el límite sin esperar de verdad.

        Args:
            clock: Reloj que mide el tiempo esperado.
            sleep: Pausa entre una comprobación y la siguiente.
            timeout_seconds: Tiempo máximo de espera; por defecto 5 minutos.
            poll_seconds: Segundos entre comprobaciones.
            record: Registra los pasos en la bitácora; el error de vencimiento genera la captura.
        """
        self._clock = clock
        self._sleep = sleep
        self._timeout = timeout_seconds
        self._poll = poll_seconds
        self._record = record

    def wait_if_present(self, page: LoginPage, reporter: ProgressReporter) -> None:
        """Espera el captcha de la página, si aparece."""
        self.wait_until_resolved(lambda: captcha_visible(page), reporter)

    def wait_until_resolved(
        self, is_present: Callable[[], bool], reporter: ProgressReporter
    ) -> None:
        """Espera mientras ``is_present`` indique que el captcha sigue sin resolverse.

        Args:
            is_present: Indica si el captcha sigue visible.
            reporter: Canal para avisar ``awaiting_captcha`` y ``captcha_resolved``.

        Raises:
            JobFailedError: ``CAPTCHA_TIMEOUT`` si nadie lo resuelve dentro del límite.
        """
        if not is_present():
            return
        number, name = _CAPTCHA_STEP
        notify: StepRecorder = self._record or (lambda *_: None)
        started = self._clock.now()
        reporter.awaiting_captcha()
        notify(number, name, AuditStatus.CAPTCHA, "Captcha pendiente; esperando a que se resuelva.")
        while is_present():
            if (self._clock.now() - started).total_seconds() >= self._timeout:
                minutes = int(self._timeout // 60)
                notify(number, name, AuditStatus.ERROR, "Tiempo de espera del captcha agotado.")
                raise JobFailedError(
                    ErrorCode.CAPTCHA_TIMEOUT,
                    f"El captcha no se resolvió en {minutes} minutos. "
                    "Vuelva a lanzar la descarga y resuélvalo en la ventana de Edge.",
                )
            self._sleep(self._poll)
        reporter.captcha_resolved()
        notify(number, name, AuditStatus.OK, "Captcha resuelto.")
