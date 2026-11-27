"""Ejecutor real de trabajos: sesión del portal, listados y entrega al servicio de descarga.

Implementa el puerto ``JobRunner`` en lugar del ejecutor simulado, sin tocar los endpoints. El
navegador solo se abre para los listados y se cierra antes de descargar los XML, que usan el web
service público a través de ``DownloadFromListing``, el mismo servicio que usa el trabajo que parte
de un listado subido. La clave del SRI vive solo en variables locales. Un reintento no abre el
portal: consulta únicamente las claves que se le indican.
"""

from collections.abc import Callable
from datetime import date
from typing import Protocol

from sri_descargas.application.ports.job_runner import (
    CancelSignal,
    ProgressReporter,
    StepRecordingReporter,
)
from sri_descargas.application.ports.listing_fetcher import ListingFetcher
from sri_descargas.application.ports.portal_session import PortalSession
from sri_descargas.application.use_cases.download_from_listing import DownloadFromListing
from sri_descargas.application.use_cases.fetch_voucher_listings import FetchedListings
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import JobSummary, NotDownloadedKey
from sri_descargas.domain.portal_credentials import PortalCredentials
from sri_descargas.infrastructure.sri_portal.portal_login import StepRecorder
from sri_descargas.infrastructure.sri_portal.reconnecting_listing_fetcher import (
    ReconnectingListingFetcher,
)

_MISSING_SRI_KEY_MESSAGE = "El trabajo no trae la clave del SRI que necesita para iniciar sesión."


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
        download_from_listing: DownloadFromListing,
    ) -> None:
        """Recibe la sesión, la fábrica de listados por trabajo y el servicio de descarga.

        Args:
            session: Sesión del portal; se abre solo para los listados.
            fetcher_factory: Crea el listador de la página autenticada de la sesión.
            listings_factory: Crea el caso de uso de listados con el listador del trabajo, que
                reinicia la sesión si el portal rechaza el captcha.
            download_from_listing: Servicio que selecciona, descarga y concilia las claves.
        """
        self._session = session
        self._fetcher_factory = fetcher_factory
        self._listings_factory = listings_factory
        self._download_from_listing = download_from_listing

    def run(self, job: DownloadJob, reporter: ProgressReporter, cancel: CancelSignal) -> JobSummary:
        """Ejecuta el trabajo y devuelve su resumen de conciliación.

        Raises:
            JobFailedError: Si el login es rechazado, el captcha vence, el portal o el web service
                fallan, o el disco no permite escribir (``STORAGE_ERROR``).
        """
        record = reporter.record_step if isinstance(reporter, StepRecordingReporter) else None
        valid: list[str]
        invalid: tuple[NotDownloadedKey, ...]
        if job.kind is JobKind.RETRY:
            valid, invalid = list(job.keys_to_query), ()
        else:
            fetched = self._list(job, reporter, cancel, record)
            valid = [key.access_key for key in fetched.valid_keys]
            invalid = fetched.invalid_keys
        return self._download_from_listing.execute(job, valid, invalid, reporter, cancel)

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
