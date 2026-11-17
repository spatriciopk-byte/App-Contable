"""Caso de uso crear trabajo de descarga: valida, respeta el turno único y lo entrega a ejecutar."""

from collections.abc import Callable, Sequence
from uuid import uuid4

from sri_descargas.application.job_errors import JobInProgressError
from sri_descargas.application.job_snapshot import JobSnapshot
from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_repository import JobRepository
from sri_descargas.application.ports.job_scheduler import JobScheduler
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.download_request import DownloadRequest
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.progress_estimator import compute_progress


def _new_job_id() -> str:
    """Genera un identificador UUID v4 para el trabajo."""
    return str(uuid4())


class CreateDownloadJob:
    """Crea un trabajo en ``QUEUED`` y lo entrega al programador, si no hay otro activo."""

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
        *,
        identification: str,
        password: str,
        date_from: str,
        date_to: str,
        voucher_types: Sequence[str] | None,
        download_mode: str | None,
    ) -> DownloadJob:
        """Valida la solicitud y crea el trabajo.

        Args:
            identification: Cédula o RUC del cliente.
            password: Clave del SRI; solo se guarda en memoria durante el trabajo.
            date_from: Primer día, ``AAAA-MM-DD``.
            date_to: Último día, ``AAAA-MM-DD``; se recorta a hoy si cae en el mes actual.
            voucher_types: Códigos de tipo de comprobante.
            download_mode: ``PENDING``, ``FAILED_ONLY`` o ``ALL``; ``None`` equivale a ``PENDING``.

        Returns:
            El trabajo creado, en estado ``QUEUED``.

        Raises:
            InvalidDownloadRequestError: Si la solicitud no cumple las reglas.
            JobInProgressError: Si ya hay un trabajo activo; trae su avance.
        """
        request = DownloadRequest.create(
            identification=identification,
            password=password,
            date_from=date_from,
            date_to=date_to,
            voucher_types=voucher_types,
            download_mode=download_mode,
            today=self._clock.today(),
        )
        now = self._clock.now()
        job = DownloadJob(
            job_id=self._new_job_id(),
            kind=JobKind.DOWNLOAD,
            identification=request.identification,
            password=request.password,
            date_from=request.period.date_from,
            date_to=request.period.date_to,
            effective_date_from=request.period.effective_date_from,
            effective_date_to=request.period.effective_date_to,
            voucher_types=tuple(t.value for t in request.voucher_types),
            download_mode=request.download_mode,
            created_at=now,
        )
        active = self._repository.register_if_idle(job)
        if active is not None:
            raise JobInProgressError(JobSnapshot(active, compute_progress(active, now)))
        self._scheduler.schedule(job)
        return job
