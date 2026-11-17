"""Estados de un trabajo de descarga y su clasificación en activos y finales (DG-001)."""

from enum import StrEnum


class JobStatus(StrEnum):
    """Estado de un trabajo; ``COMPLETED``, ``FAILED`` y ``CANCELLED`` no admiten transiciones."""

    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    AWAITING_CAPTCHA = "AWAITING_CAPTCHA"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

    @property
    def is_final(self) -> bool:
        """Indica si el estado es terminal (``COMPLETED``, ``FAILED`` o ``CANCELLED``)."""
        return self in (JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED)

    @property
    def is_active(self) -> bool:
        """Indica si el trabajo ocupa el turno (``QUEUED``, ``RUNNING`` o ``AWAITING_CAPTCHA``)."""
        return not self.is_final
