"""Ejecutor real de trabajos: sesión del portal, listados, selección por modo, descarga y resumen.

Implementa el puerto ``JobRunner`` en lugar del ejecutor simulado, sin tocar los endpoints. El
navegador solo se abre para los listados y se cierra antes de descargar los XML, que usan el web
service público. Cada clave se guarda en cuanto termina, así que ante una cancelación o un error de
escritura lo ya descargado queda ``DESCARGADO``. La clave del SRI vive solo en variables locales.
Un reintento no abre el portal: consulta únicamente las claves que se le indican.
"""

import threading
from collections.abc import Callable, Sequence
from dataclasses import replace
from datetime import date
from typing import Protocol

from sri_descargas.application.ports.job_runner import (
    CancelSignal,
    ProgressReporter,
    StepRecordingReporter,
)
from sri_descargas.application.ports.key_state_repository import KeyStateRepository
from sri_descargas.application.ports.listing_fetcher import ListingFetcher
from sri_descargas.application.ports.portal_session import PortalSession
from sri_descargas.application.use_cases.download_voucher_xml import DownloadVoucherXml, KeyResult
from sri_descargas.application.use_cases.fetch_voucher_listings import FetchedListings
from sri_descargas.domain.access_key import issue_date, issue_month, voucher_type_code
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import JobSummary, NotDownloadedKey, OutputFolder, Progress
from sri_descargas.domain.key_selection import select_keys
from sri_descargas.domain.portal_credentials import PortalCredentials
from sri_descargas.domain.reconciliation import reconcile
from sri_descargas.infrastructure.filesystem.output_layout import OutputLayout
from sri_descargas.infrastructure.sri_portal.portal_login import StepRecorder
from sri_descargas.infrastructure.sri_portal.reconnecting_listing_fetcher import (
    ReconnectingListingFetcher,
)

_DOWNLOAD_STEP = (5, "descarga-xml")
_RECONCILIATION_STEP = (6, "conciliacion")
_MISSING_SRI_KEY_MESSAGE = "El trabajo no trae la clave del SRI que necesita para iniciar sesión."
_RESOLVED_STATES = frozenset(
    {KeyFinalStatus.DOWNLOADED, KeyFinalStatus.NOT_AUTHORIZED, KeyFinalStatus.MISSING}
)


class ListingsUseCase(Protocol):
    """Contrato del caso de uso de listados que el ejecutor crea para cada trabajo."""

    def execute(
        self,
        identification: str,
        voucher_types: tuple[VoucherType, ...],
        date_from: date,
        date_to: date,
        cancel: CancelSignal | None = None,
    ) -> FetchedListings:
        """Obtiene los listados del período y devuelve sus claves."""
        ...


class RealJobRunner[PageT]:
    """Ejecuta un trabajo de descarga de punta a punta con las piezas inyectadas por puerto."""

    def __init__(
        self,
        session: PortalSession[PageT],
        fetcher_factory: Callable[[PageT, ProgressReporter, StepRecorder | None], ListingFetcher],
        listings_factory: Callable[[ListingFetcher], ListingsUseCase],
        download: DownloadVoucherXml,
        key_states: KeyStateRepository,
        layout: OutputLayout,
    ) -> None:
        """Recibe la sesión, la fábrica de listados por trabajo, el descargador y el estado.

        Args:
            session: Sesión del portal; se abre solo para los listados.
            fetcher_factory: Crea el listador de la página autenticada de la sesión.
            listings_factory: Crea el caso de uso de listados con el listador del trabajo, que
                reinicia la sesión si el portal rechaza el captcha.
            download: Descargador del XML de cada clave.
            key_states: Estado de las claves por cliente, para reanudar sin duplicar.
            layout: Carpetas de salida, para informar las de cada mes.
        """
        self._session = session
        self._fetcher_factory = fetcher_factory
        self._listings_factory = listings_factory
        self._download = download
        self._key_states = key_states
        self._layout = layout

    def run(self, job: DownloadJob, reporter: ProgressReporter, cancel: CancelSignal) -> JobSummary:
        """Ejecuta el trabajo y devuelve su resumen de conciliación.

        Raises:
            JobFailedError: Si el login es rechazado, el captcha vence, el portal o el web service
                fallan, o el disco no permite escribir (``STORAGE_ERROR``).
        """
        record = reporter.record_step if isinstance(reporter, StepRecordingReporter) else None
        valid: list[str]
        invalid: Sequence[NotDownloadedKey]
        if job.kind is JobKind.RETRY:
            valid, invalid = list(job.keys_to_query), ()
        else:
            fetched = self._list(job, reporter, cancel, record)
            valid = [key.access_key for key in fetched.valid_keys]
            invalid = fetched.invalid_keys
            for entry in invalid:
                self._key_states.record_state(
                    job.identification, entry.access_key, KeyFinalStatus.INVALID
                )
        states = self._key_states.states_for(job.identification)
        selected = (
            tuple(dict.fromkeys(valid))
            if job.kind is JobKind.RETRY
            else select_keys(valid, states, job.download_mode)
        )
        if selected and not cancel.is_set():
            try:
                self._download_keys(job, selected, reporter, cancel, record)
            except JobFailedError as error:
                error.summary = self._summarize(job, valid, invalid, reporter, False, record)
                raise
        return self._summarize(job, valid, invalid, reporter, not cancel.is_set(), record)

    def _list(
        self,
        job: DownloadJob,
        reporter: ProgressReporter,
        cancel: CancelSignal,
        record: StepRecorder | None,
    ) -> FetchedListings:
        """Abre la sesión, obtiene los listados y cierra el navegador al terminar.

        Si el portal rechaza el captcha, el listador reinicia la sesión y continúa.
        """
        if job.password is None:
            raise JobFailedError(ErrorCode.INTERNAL_ERROR, _MISSING_SRI_KEY_MESSAGE)
        credentials = PortalCredentials(job.identification, job.password)
        fetcher = ReconnectingListingFetcher(
            self._session,
            credentials,
            reporter,
            lambda page: self._fetcher_factory(page, reporter, record),
            record=record,
            cancel=cancel,
        )
        try:
            fetcher.open()
            listings = self._listings_factory(fetcher)
            return listings.execute(
                job.identification,
                tuple(VoucherType(code) for code in job.voucher_types),
                job.effective_date_from,
                job.effective_date_to,
                cancel,
            )
        finally:
            fetcher.close()
            del credentials

    def _download_keys(
        self,
        job: DownloadJob,
        selected: Sequence[str],
        reporter: ProgressReporter,
        cancel: CancelSignal,
        record: StepRecorder | None,
    ) -> None:
        """Descarga las claves guardando su estado y su avance en cuanto terminan."""
        total = len(selected)
        base = Progress.initial().with_step(
            ProgressStep.DOWNLOADING_XML, f"Descargando {total} comprobantes."
        )
        reporter.report(replace(base, downloaded=0, total=total, remaining=total))
        self._notify(record, _DOWNLOAD_STEP, AuditStatus.START, f"{total} claves por descargar.")
        lock = threading.Lock()
        counts = {"processed": 0, "downloaded": 0}

        def on_result(result: KeyResult) -> None:
            self._save_result(job.identification, result)
            with lock:
                counts["processed"] += 1
                counts["downloaded"] += 1 if result.downloaded else 0
                progress = replace(
                    base,
                    current_month=issue_month(result.access_key),
                    current_day=issue_date(result.access_key),
                    downloaded=counts["downloaded"],
                    total=total,
                    remaining=total - counts["processed"],
                )
                reporter.report(progress)

        try:
            self._download.execute_all(job.job_id, job.identification, selected, cancel, on_result)
        except JobFailedError as error:
            self._notify(record, _DOWNLOAD_STEP, AuditStatus.ERROR, error.message)
            raise
        self._notify(
            record,
            _DOWNLOAD_STEP,
            AuditStatus.OK,
            f"{counts['downloaded']} de {total} claves descargadas.",
        )

    def _save_result(self, identification: str, result: KeyResult) -> None:
        """Guarda el estado final de la clave y, si no se descargó, su detalle."""
        if result.downloaded or result.not_downloaded is None:
            self._key_states.record_state(
                identification, result.access_key, KeyFinalStatus.DOWNLOADED
            )
            return
        self._key_states.record_detail(identification, result.not_downloaded)
        self._key_states.record_state(
            identification, result.access_key, result.not_downloaded.status
        )

    def _summarize(
        self,
        job: DownloadJob,
        valid: Sequence[str],
        invalid: Sequence[NotDownloadedKey],
        reporter: ProgressReporter,
        complete: bool,
        record: StepRecorder | None,
    ) -> JobSummary:
        """Concilia lo resuelto de las claves del trabajo y arma el resumen.

        Con ``complete`` falso (trabajo cancelado o fallido) las claves a las que no se llegó no
        se cuentan y los totales no tienen que cuadrar.
        """
        reporter.report(
            Progress.initial().with_step(ProgressStep.GENERATING_OUTPUTS, "Conciliando los datos.")
        )
        identification = job.identification
        states = self._key_states.states_for(identification)
        details = self._key_states.details_for(identification)
        resolved = [key for key in dict.fromkeys(valid) if states.get(key) in _RESOLVED_STATES]
        downloaded = {key for key in resolved if states[key] is KeyFinalStatus.DOWNLOADED}
        not_downloaded = [
            details.get(key) or _bare_detail(key, states[key])
            for key in resolved
            if key not in downloaded
        ]
        months = sorted({issue_month(key) for key in downloaded})
        outputs = [
            OutputFolder(month, str(self._layout.month_directory(identification, month)), None)
            for month in months
        ]
        summary = reconcile(
            resolved,
            invalid,
            downloaded,
            not_downloaded,
            job.effective_date_from,
            job.effective_date_to,
            outputs,
            complete=complete,
        )
        totals = summary.totals
        self._notify(
            record,
            _RECONCILIATION_STEP,
            AuditStatus.OK,
            f"{totals.downloaded} descargadas, {totals.not_authorized} no autorizadas, "
            f"{totals.missing} faltantes, {totals.invalid} inválidas de {totals.listed} claves.",
        )
        return summary

    @staticmethod
    def _notify(
        record: StepRecorder | None, step: tuple[int, str], status: AuditStatus, detail: str
    ) -> None:
        """Registra un paso en la bitácora, si el reportero lo permite."""
        if record is not None:
            record(step[0], step[1], status, detail)


def _bare_detail(access_key: str, status: KeyFinalStatus) -> NotDownloadedKey:
    """Detalle mínimo de una clave no descargada cuyo motivo no se conserva."""
    return NotDownloadedKey(
        access_key=access_key,
        voucher_type=voucher_type_code(access_key),
        issue_date=issue_date(access_key),
        status=status,
        reason=None,
        sri_message=None,
        attempts=0,
    )
