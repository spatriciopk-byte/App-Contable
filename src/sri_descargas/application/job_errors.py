"""Errores de los casos de uso de trabajos de descarga; la interfaz los traduce a HTTP."""

from sri_descargas.application.job_snapshot import JobSnapshot


class JobInProgressError(Exception):
    """Ya hay un trabajo activo: se rechaza el nuevo (``409 JOB_IN_PROGRESS``).

    Attributes:
        active: Foto del trabajo que ocupa el turno, con su avance.
    """

    def __init__(self, active: JobSnapshot) -> None:
        """Crea el error con la foto del trabajo activo."""
        super().__init__("Ya hay un trabajo de descarga en curso.")
        self.active = active


class JobAlreadyFinishedError(Exception):
    """El trabajo ya terminó y no admite cancelación (``409 JOB_ALREADY_FINISHED``)."""

    def __init__(self) -> None:
        """Crea el error con su mensaje en español."""
        super().__init__("El trabajo de descarga ya terminó.")


class JobNotRetryableError(Exception):
    """El trabajo no tiene claves ``FALTANTE`` que reintentar (``409 JOB_NOT_RETRYABLE``)."""

    def __init__(self) -> None:
        """Crea el error con su mensaje en español."""
        super().__init__("El trabajo no tiene claves faltantes que reintentar.")


class JobNotFoundError(Exception):
    """El trabajo consultado no existe (``404 JOB_NOT_FOUND``)."""

    def __init__(self) -> None:
        """Crea el error con su mensaje en español."""
        super().__init__("No existe un trabajo con ese identificador.")
