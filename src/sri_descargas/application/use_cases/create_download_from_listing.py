"""Caso de uso crear trabajo desde un listado subido: valida el archivo del SRI y lo deja en cola.

Recibe el ``.txt`` tal como lo descarga el SRI y lo lee con la misma lectura que el listado del
portal. El cliente sale de ``IDENTIFICACION_RECEPTOR`` (un solo valor válido), y el período y los
tipos, de las propias claves. Todo se valida antes de ocupar el turno del trabajo único: un listado
inválido nunca crea un trabajo. El trabajo no usa el portal ni lleva la clave del SRI.
"""

from collections.abc import Callable
from uuid import uuid4

from sri_descargas.application.job_errors import JobInProgressError
from sri_descargas.application.job_snapshot import JobSnapshot
from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_repository import JobRepository
from sri_descargas.application.ports.job_scheduler import JobScheduler
from sri_descargas.domain.access_key import issue_date
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.download_request import resolve_download_mode
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.identification import is_valid_identification, mask_identification
from sri_descargas.domain.job_errors import (
    InvalidDownloadRequestError,
    InvalidListingFileError,
    ListingIdentificationMismatchError,
)
from sri_descargas.domain.progress_estimator import compute_progress
from sri_descargas.domain.voucher_listing import (
    ListingFormatError,
    ParsedListing,
    listing_recipients,
    parse_listing,
)

_INVALID_IDENTIFICATION = "La identificación no es una cédula ni un RUC válidos."


def _new_job_id() -> str:
    """Genera un identificador UUID v4 para el trabajo."""
    return str(uuid4())


def _read_listing(content: bytes) -> tuple[ParsedListing, tuple[str, ...]]:
    """Lee las claves y los receptores del listado o explica por qué no sirve."""
    if not content.strip():
        raise InvalidListingFileError("El listado está vacío.")
    try:
        parsed = parse_listing(content)
        recipients = listing_recipients(content)
    except ListingFormatError as error:
        raise InvalidListingFileError(str(error)) from error
    if not parsed.valid_keys:
        raise InvalidListingFileError("El listado no trae ninguna clave de acceso válida.")
    return parsed, recipients


def _single_recipient(recipients: tuple[str, ...]) -> str:
    """Devuelve el único receptor válido del listado o explica por qué no hay uno."""
    if len(recipients) > 1:
        raise InvalidListingFileError(
            f"El listado trae comprobantes de {len(recipients)} receptores distintos; "
            "un trabajo procesa un solo cliente."
        )
    recipient = recipients[0]
    if not recipient:
        raise InvalidListingFileError(
            "El listado trae filas con clave de acceso y sin identificación del receptor."
        )
    if not is_valid_identification(recipient):
        raise InvalidListingFileError(
            "La identificación del receptor del listado no es una cédula ni un RUC válidos."
        )
    return recipient


class CreateDownloadFromListing:
    """Crea un trabajo ``LISTING`` en ``QUEUED`` y lo entrega al programador, si no hay otro."""

    def __init__(
        self,
        repository: JobRepository,
        scheduler: JobScheduler,
        clock: Clock,
        new_job_id: Callable[[], str] = _new_job_id,
    ) -> None:
        """Recibe el registro de trabajos, el programador, el reloj y el generador de ids."""
        self._repository = repository
        self._scheduler = scheduler
        self._clock = clock
        self._new_job_id = new_job_id

    def execute(
        self,
        content: bytes,
        identification: str | None = None,
        download_mode: str | None = None,
    ) -> DownloadJob:
        """Valida el listado y los campos del formulario y crea el trabajo.

        Args:
            content: Bytes del listado del SRI tal como llegaron; no se conservan.
            identification: Cédula o RUC que el usuario espera; si se envía, debe coincidir con
                el receptor del listado.
            download_mode: ``PENDING``, ``FAILED_ONLY`` o ``ALL``; ``None`` equivale a ``PENDING``.

        Returns:
            El trabajo creado, en estado ``QUEUED``.

        Raises:
            InvalidDownloadRequestError: Si ``identification`` o ``download_mode`` no son válidos.
            InvalidListingFileError: Si el listado no sirve (formato, sin claves, receptores).
            ListingIdentificationMismatchError: Si ``identification`` no es la del receptor.
            JobInProgressError: Si ya hay un trabajo activo; trae su avance.
        """
        mode = self._validate_fields(identification, download_mode)
        parsed, recipients = _read_listing(content)
        recipient = _single_recipient(recipients)
        if identification is not None and identification != recipient:
            raise ListingIdentificationMismatchError(
                "La identificación enviada no coincide con la del receptor del listado "
                f"({mask_identification(recipient)})."
            )
        issued = [issue_date(key.access_key) for key in parsed.valid_keys]
        now = self._clock.now()
        job = DownloadJob(
            job_id=self._new_job_id(),
            kind=JobKind.LISTING,
            identification=recipient,
            password=None,
            date_from=min(issued),
            date_to=max(issued),
            effective_date_from=min(issued),
            effective_date_to=max(issued),
            voucher_types=tuple(sorted({key.voucher_type for key in parsed.valid_keys})),
            download_mode=mode,
            created_at=now,
            keys_to_query=tuple(key.access_key for key in parsed.valid_keys),
            invalid_keys=parsed.invalid_keys,
        )
        active = self._repository.register_if_idle(job)
        if active is not None:
            raise JobInProgressError(JobSnapshot(active, compute_progress(active, now)))
        self._scheduler.schedule(job)
        return job

    @staticmethod
    def _validate_fields(identification: str | None, download_mode: str | None) -> DownloadMode:
        """Valida los campos del formulario reuniendo todas las razones de rechazo."""
        reasons: list[str] = []
        if identification is not None and not is_valid_identification(identification):
            reasons.append(_INVALID_IDENTIFICATION)
        mode = DownloadMode.PENDING
        try:
            mode = resolve_download_mode(download_mode)
        except InvalidDownloadRequestError as error:
            reasons.extend(error.reasons)
        if reasons:
            raise InvalidDownloadRequestError(tuple(reasons))
        return mode
