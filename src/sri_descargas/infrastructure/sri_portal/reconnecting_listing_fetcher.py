"""Listados que sobreviven a un captcha rechazado: espera, vuelve a iniciar sesión y reintenta.

Envuelve a ``ListingFetcher``: cuando el portal responde «Captcha incorrecta» cierra el navegador,
espera con una pausa creciente, abre una sesión nueva (perfil nuevo y login) y repite la misma
consulta, así que el recorrido continúa donde se quedó y lo ya obtenido no se pierde. Si agota las
esperas, el error del SRI llega tal cual al trabajo. Nunca resuelve el captcha por su cuenta.
"""

import time
from collections.abc import Callable, Sequence
from contextlib import AbstractContextManager, ExitStack

from sri_descargas.application.ports.job_runner import CancelSignal, ProgressReporter
from sri_descargas.application.ports.listing_fetcher import ListingFetcher
from sri_descargas.application.ports.portal_session import PortalSession
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.job_errors import CaptchaRejectedError
from sri_descargas.domain.job_models import Progress
from sri_descargas.domain.portal_credentials import PortalCredentials
from sri_descargas.infrastructure.sri_portal.portal_login import StepRecorder

# Segundos de espera antes de cada reintento: 20 s, 40 s, 80 s, 160 s y 300 s
DEFAULT_WAITS_SECONDS = (20.0, 40.0, 80.0, 160.0, 300.0)
_RETRY_STEP = (4, "listado-reintento")


class ReconnectingListingFetcher[PageT]:
    """Implementa ``ListingFetcher`` abriendo la sesión del portal y reabriéndola si hace falta."""

    def __init__(
        self,
        session: PortalSession[PageT],
        credentials: PortalCredentials,
        reporter: ProgressReporter,
        fetcher_factory: Callable[[PageT], ListingFetcher],
        record: StepRecorder | None = None,
        cancel: CancelSignal | None = None,
        waits: Sequence[float] = DEFAULT_WAITS_SECONDS,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        """Recibe la sesión, las credenciales y cómo crear el listador de una página.

        Args:
            session: Sesión del portal; cada reconexión abre una nueva.
            credentials: Identificación y clave del cliente, solo en memoria.
            reporter: Canal de avance y de captcha del trabajo.
            fetcher_factory: Crea el listador de la página recién autenticada.
            record: Registra cada reintento en la bitácora.
            cancel: Señal de cancelación; corta las esperas.
            waits: Segundos de espera antes de cada reintento; su longitud es el máximo.
            sleep: Pausa de un segundo, inyectable para probar sin esperar.
        """
        self._session = session
        self._credentials = credentials
        self._reporter = reporter
        self._fetcher_factory = fetcher_factory
        self._record = record
        self._cancel = cancel
        self._waits = tuple(waits)
        self._sleep = sleep
        self._stack: ExitStack | None = None
        self._fetcher: ListingFetcher | None = None

    def open(self) -> None:
        """Inicia sesión en el portal; los errores de login salen aquí, antes de consultar."""
        self._reporter.report(
            Progress.initial().with_step(ProgressStep.LOGGING_IN, "Iniciando sesión.")
        )
        stack = ExitStack()
        try:
            page = stack.enter_context(self._open_session())
        except BaseException:
            stack.close()
            raise
        self._stack = stack
        self._reporter.report(
            Progress.initial().with_step(
                ProgressStep.FETCHING_LISTINGS, "Consultando los listados."
            )
        )
        self._fetcher = self._fetcher_factory(page)

    def close(self) -> None:
        """Cierra el navegador y borra el perfil; es seguro llamarlo varias veces."""
        stack, self._stack, self._fetcher = self._stack, None, None
        if stack is not None:
            stack.close()

    def ensure_enabled(self, voucher_type: VoucherType) -> None:
        """Comprueba que el tipo esté habilitado, sin tocar el portal."""
        self._current().ensure_enabled(voucher_type)

    def fetch(self, voucher_type: VoucherType, year: int, month: int, day: int | None) -> bytes:
        """Consulta el portal; ante «Captcha incorrecta» espera, reinicia la sesión y repite."""
        attempt = 0
        while True:
            try:
                return self._current().fetch(voucher_type, year, month, day)
            except CaptchaRejectedError as error:
                if attempt >= len(self._waits) or self._cancelled():
                    raise
                seconds = self._waits[attempt]
                attempt += 1
                self._notify(
                    f"{error.message} Se reiniciará la sesión en {seconds:.0f} s "
                    f"(reintento {attempt} de {len(self._waits)})."
                )
                self.close()
                self._wait(seconds)
                if self._cancelled():
                    return b""
                self.open()

    def _open_session(self) -> AbstractContextManager[PageT]:
        """Abre una sesión nueva del portal con las credenciales del trabajo."""
        return self._session.open(self._credentials, self._reporter)

    def _current(self) -> ListingFetcher:
        """Devuelve el listador de la sesión abierta."""
        if self._fetcher is None:
            self.open()
        assert self._fetcher is not None  # noqa: S101 - ``open`` siempre lo deja asignado
        return self._fetcher

    def _cancelled(self) -> bool:
        """Indica si se pidió cancelar el trabajo."""
        return self._cancel is not None and self._cancel.is_set()

    def _wait(self, seconds: float) -> None:
        """Espera segundo a segundo para poder cortar la espera si se cancela el trabajo."""
        for _ in range(int(seconds)):
            if self._cancelled():
                return
            self._sleep(1)

    def _notify(self, detail: str) -> None:
        """Registra el reintento en la bitácora, sin captura: el error ya la generó."""
        if self._record is not None:
            number, name = _RETRY_STEP
            self._record(number, name, AuditStatus.OK, detail)
