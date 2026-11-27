"""Composición del ejecutor real: une el portal, el web service y el almacenamiento en disco.

Es el único lugar que conoce las piezas concretas (Playwright con Edge, el cliente SOAP con su
lista blanca de dominios, los reintentos y las carpetas de salida) y las entrega al
``RealJobRunner`` por sus puertos. La API solo llama a ``build_real_job_runner``.
"""

from playwright.sync_api import Page

from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.application.ports.key_state_repository import KeyStateRepository
from sri_descargas.application.ports.listing_fetcher import ListingFetcher
from sri_descargas.application.use_cases.download_from_listing import DownloadFromListing
from sri_descargas.application.use_cases.download_voucher_xml import DownloadVoucherXml
from sri_descargas.application.use_cases.fetch_voucher_listings import FetchVoucherListings
from sri_descargas.domain.allowlist import Allowlist
from sri_descargas.domain.outbound_url_guard import OutboundUrlGuard
from sri_descargas.infrastructure.config.app_settings import AppSettings
from sri_descargas.infrastructure.filesystem.listing_file_store import ListingFileStore
from sri_descargas.infrastructure.filesystem.output_layout import OutputLayout
from sri_descargas.infrastructure.filesystem.xml_voucher_store import XmlVoucherStore
from sri_descargas.infrastructure.http.retry_policy import (
    ConcurrencyLimiter,
    RetryingAuthorizationService,
    RetryPolicy,
)
from sri_descargas.infrastructure.real_job_runner import ListingsUseCase, RealJobRunner
from sri_descargas.infrastructure.sri_portal.captcha_waiter import CaptchaWaiter
from sri_descargas.infrastructure.sri_portal.playwright_listing_fetcher import (
    PlaywrightListingFetcher,
    PlaywrightListingPage,
)
from sri_descargas.infrastructure.sri_portal.playwright_portal_session import (
    PlaywrightPortalSession,
)
from sri_descargas.infrastructure.sri_portal.playwright_screenshot_capturer import (
    PlaywrightScreenshotCapturer,
)
from sri_descargas.infrastructure.sri_portal.portal_login import StepRecorder
from sri_descargas.infrastructure.sri_portal.portal_voucher_types import default_registry
from sri_descargas.infrastructure.sri_web_service.soap_authorization_client import (
    create_authorization_client,
)


def build_real_job_runner(
    settings: AppSettings,
    allowlist: Allowlist,
    clock: Clock,
    key_states: KeyStateRepository,
    screenshots: PlaywrightScreenshotCapturer,
) -> RealJobRunner[Page]:
    """Arma el ejecutor real con Edge, el web service del SRI y las carpetas configuradas.

    Args:
        settings: Configuración de arranque (carpetas de salida y de perfiles).
        allowlist: Lista blanca; las consultas al SRI solo salen hacia sus dominios permitidos.
        clock: Reloj del motor.
        key_states: Estado de las claves por cliente, compartido con el reintento.
        screenshots: Capturador que la bitácora usa en los eventos de error; la sesión le
            adjunta la página mientras el navegador está abierto.

    Returns:
        El ejecutor listo para usarse como ``JobRunner``.
    """
    layout = OutputLayout(settings.output_dir)
    guard = OutboundUrlGuard(allowlist)
    authorization = RetryingAuthorizationService(
        create_authorization_client(guard), RetryPolicy(), ConcurrencyLimiter()
    )
    download = DownloadVoucherXml(authorization, XmlVoucherStore(layout))
    registry = default_registry()
    listing_store = ListingFileStore(layout)
    session = PlaywrightPortalSession[Page](settings.profiles_dir, page_hook=screenshots.attached)

    def fetcher_factory(
        page: Page, reporter: ProgressReporter, record: StepRecorder | None
    ) -> PlaywrightListingFetcher:
        return PlaywrightListingFetcher(
            PlaywrightListingPage(page),
            registry,
            CaptchaWaiter(clock, record=record),
            reporter,
            record,
        )

    def listings_factory(fetcher: ListingFetcher) -> ListingsUseCase:
        return FetchVoucherListings(fetcher, listing_store, clock)

    download_from_listing = DownloadFromListing(download, key_states, layout.month_directory)
    return RealJobRunner(session, fetcher_factory, listings_factory, download_from_listing)
