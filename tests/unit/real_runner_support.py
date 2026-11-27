"""Apoyo de pruebas del ejecutor real: dobles de sesión, listado, consulta al SRI y almacén."""

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import replace
from datetime import date
from pathlib import Path
from threading import Event

from sri_descargas.application.ports.authorization_service import CountedAuthorizationService
from sri_descargas.application.ports.job_runner import CancelSignal, ProgressReporter
from sri_descargas.application.use_cases.download_from_listing import DownloadFromListing
from sri_descargas.application.use_cases.download_voucher_xml import DownloadVoucherXml
from sri_descargas.application.use_cases.fetch_voucher_listings import (
    FetchedListings,
    ListingOutcome,
)
from sri_descargas.domain.authorization_response import AuthorizationResponse, CountedAuthorization
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.existing_xml_state_enum import ExistingXmlState
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import NotDownloadedKey, Progress
from sri_descargas.domain.portal_credentials import PortalCredentials
from sri_descargas.domain.voucher_listing import ListedKey
from sri_descargas.infrastructure.filesystem.output_layout import OutputLayout
from sri_descargas.infrastructure.memory.in_memory_key_state_repository import (
    InMemoryKeyStateRepository,
)
from sri_descargas.infrastructure.real_job_runner import RealJobRunner
from tests.unit.access_key_support import make_access_key
from tests.unit.test_download_job import make_job

AUTHORIZED = AuthorizationResponse("AUTORIZADO", "1", "2026-03-11", "PRODUCCIÓN", "<factura/>", ())
NOT_AUTHORIZED = AuthorizationResponse("NO AUTORIZADO", None, None, None, None, ())


def march_key(day: int, sequence: int) -> str:
    """Clave ficticia emitida en marzo de 2026, el rango de ``make_job``."""
    return make_access_key(date(2026, 3, day), sequence=sequence)


def listed(access_key: str) -> ListedKey:
    """Clave válida del listado, con su tipo y su mes de emisión."""
    return ListedKey(access_key, access_key[8:10], f"{access_key[4:8]}-{access_key[2:4]}")


def invalid_key(text: str = "12345") -> NotDownloadedKey:
    """Clave inválida del listado."""
    return NotDownloadedKey(text, None, None, KeyFinalStatus.INVALID, None, None, 0)


def fetched(valid: Sequence[str], invalid: Sequence[NotDownloadedKey] = ()) -> FetchedListings:
    """Resultado de listar el período con las claves indicadas."""
    return FetchedListings(
        tuple(listed(key) for key in valid),
        tuple(invalid),
        (),
        0,
        (ListingOutcome(VoucherType.INVOICE, "2026-03", len(valid), None),),
    )


class EventLog:
    """Bitácora de eventos compartida por los dobles para comprobar el orden de las llamadas."""

    def __init__(self) -> None:
        """Empieza vacía."""
        self.events: list[str] = []


class FakeSession:
    """Sesión del portal de prueba: anota apertura y cierre y entrega una «página»."""

    def __init__(self, log: EventLog, fail_with: Exception | None = None) -> None:
        """Puede fallar al abrir, como un login rechazado."""
        self._log = log
        self._fail_with = fail_with
        self.credentials: list[PortalCredentials] = []

    def open(self, credentials: PortalCredentials, reporter: ProgressReporter) -> object:
        self.credentials.append(credentials)
        return self._session()

    @contextmanager
    def _session(self) -> Iterator[str]:
        self._log.events.append("open")
        if self._fail_with is not None:
            raise self._fail_with
        try:
            yield "pagina"
        finally:
            self._log.events.append("close")


class FakeListings:
    """Caso de uso de listados de prueba: devuelve lo programado y anota cómo se llamó."""

    def __init__(
        self,
        log: EventLog,
        result: FetchedListings,
        fail_with: Exception | None = None,
        cancel_during: Event | None = None,
    ) -> None:
        """Recibe el resultado, un posible fallo y una señal que activar al listar."""
        self._log = log
        self._result = result
        self._fail_with = fail_with
        self._cancel_during = cancel_during
        self.calls: list[tuple[str, tuple[VoucherType, ...], date, date]] = []

    def execute(
        self,
        identification: str,
        voucher_types: tuple[VoucherType, ...],
        date_from: date,
        date_to: date,
        cancel: CancelSignal | None = None,
    ) -> FetchedListings:
        self._log.events.append("list")
        self.calls.append((identification, voucher_types, date_from, date_to))
        if self._cancel_during is not None:
            self._cancel_during.set()
        if self._fail_with is not None:
            raise self._fail_with
        return self._result


class ScriptedAuthorization:
    """Consulta al SRI de prueba: respuesta por clave (o un error) y anota cada consulta."""

    def __init__(
        self,
        log: EventLog,
        responses: dict[str, AuthorizationResponse | Exception] | None = None,
        default: AuthorizationResponse = AUTHORIZED,
        cancel_after: tuple[Event, int] | None = None,
    ) -> None:
        """Recibe las respuestas por clave, la de por defecto y cuándo activar una cancelación."""
        self._log = log
        self.responses: dict[str, AuthorizationResponse | Exception] = responses or {}
        self._default = default
        self._cancel_after = cancel_after
        self.calls: list[str] = []

    def authorize_counted(self, access_key: str) -> CountedAuthorization:
        self._log.events.append("authorize")
        self.calls.append(access_key)
        if self._cancel_after and len(self.calls) == self._cancel_after[1]:
            self._cancel_after[0].set()
        response = self.responses.get(access_key, self._default)
        if isinstance(response, Exception):
            raise response
        return CountedAuthorization(response, 1)


class MemoryStore:
    """Almacén de XML de prueba en memoria, con un posible fallo de disco desde cierta clave."""

    def __init__(self, fail_from: int | None = None) -> None:
        """Si ``fail_from`` es 2, la segunda clave en guardarse falla con ``STORAGE_ERROR``."""
        self.saved: list[str] = []
        self._fail_from = fail_from

    def save(self, identification: str, access_key: str, response: AuthorizationResponse) -> Path:
        if self._fail_from is not None and len(self.saved) + 1 >= self._fail_from:
            from sri_descargas.domain.enums.error_code_enum import ErrorCode

            raise JobFailedError(ErrorCode.STORAGE_ERROR, "No se pudo guardar el XML.")
        self.saved.append(access_key)
        return Path(f"{access_key}.xml")

    def existing_state(self, identification: str, access_key: str) -> ExistingXmlState:
        return ExistingXmlState.VALID if access_key in self.saved else ExistingXmlState.ABSENT


class StepReporter:
    """Reportero de prueba que anota el progreso, el captcha y los pasos registrados."""

    def __init__(self) -> None:
        """Empieza vacío."""
        self.progress: list[Progress] = []
        self.steps: list[tuple[int, str, AuditStatus, str]] = []

    def report(self, progress: Progress) -> None:
        self.progress.append(progress)

    def awaiting_captcha(self) -> None:
        return None

    def captcha_resolved(self) -> None:
        return None

    def record_step(
        self, step_number: int, step_name: str, status: AuditStatus, detail: str
    ) -> None:
        self.steps.append((step_number, step_name, status, detail))


class Harness:
    """Arma el ejecutor real con dobles y deja a mano lo que las pruebas comprueban."""

    def __init__(
        self,
        tmp_path: Path,
        valid: Sequence[str],
        invalid: Sequence[NotDownloadedKey] = (),
        responses: dict[str, AuthorizationResponse | Exception] | None = None,
        cancel: Event | None = None,
        cancel_after_authorizations: int | None = None,
        cancel_during_listing: bool = False,
        session_error: Exception | None = None,
        listing_error: Exception | None = None,
        store: MemoryStore | None = None,
        key_states: InMemoryKeyStateRepository | None = None,
        authorization: CountedAuthorizationService | None = None,
    ) -> None:
        """Define qué listan, cómo responde el SRI y qué falla."""
        self.cancel = cancel or Event()
        self.log = EventLog()
        self.session = FakeSession(self.log, session_error)
        self.listings = FakeListings(
            self.log,
            fetched(valid, invalid),
            listing_error,
            self.cancel if cancel_during_listing else None,
        )
        after = (self.cancel, cancel_after_authorizations) if cancel_after_authorizations else None
        self.authorization = ScriptedAuthorization(self.log, responses, cancel_after=after)
        service = authorization or self.authorization
        self.store = store or MemoryStore()
        self.key_states = key_states or InMemoryKeyStateRepository()
        self.reporter = StepReporter()
        download = self.download = DownloadVoucherXml(service, self.store, None, max_workers=1)
        self.runner = RealJobRunner(
            self.session,
            lambda page, reporter, record: None,  # type: ignore[arg-type,return-value]
            lambda fetcher: self.listings,
            DownloadFromListing(download, self.key_states, OutputLayout(tmp_path).month_directory),
        )

    def run(self, job: DownloadJob | None = None):  # noqa: ANN201
        """Ejecuta el trabajo (el de ``make_job`` por defecto) con el reportero de prueba."""
        return self.runner.run(job or make_job(), self.reporter, self.cancel)


def retry_job(keys: Sequence[str]) -> DownloadJob:
    """Trabajo de reintento: sin clave del SRI, con las claves a consultar."""
    return replace(
        make_job(),
        kind=JobKind.RETRY,
        password=None,
        keys_to_query=tuple(keys),
    )


def listing_job(keys: Sequence[str], invalid: Sequence[NotDownloadedKey] = ()) -> DownloadJob:
    """Trabajo desde un listado subido: sin clave del SRI, con las claves ya leídas."""
    return replace(
        make_job(),
        kind=JobKind.LISTING,
        password=None,
        keys_to_query=tuple(keys),
        invalid_keys=tuple(invalid),
    )
