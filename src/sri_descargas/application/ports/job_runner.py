"""Puerto JobRunner: ejecuta un trabajo de descarga sin que el ciclo de vida conozca cómo.

Conectar la descarga real o agregar otra implementación no exige modificar los endpoints ni los
casos de uso (ADR-007). El ejecutor informa su avance con un ``ProgressReporter``, consulta una
señal de cancelación y, si falla, lanza ``JobFailedError``.
"""

from collections.abc import Callable
from typing import Protocol, runtime_checkable

from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.job_models import JobSummary, Progress

# Registra un paso del trabajo en la bitácora: número, nombre, estado y detalle
StepRecorder = Callable[[int, str, AuditStatus, str], object]


class CancelSignal(Protocol):
    """Señal que indica que el trabajo debe detenerse; ``threading.Event`` la cumple."""

    def is_set(self) -> bool:
        """Devuelve ``True`` cuando se pidió cancelar el trabajo."""
        ...


class ProgressReporter(Protocol):
    """Canal por el que el ejecutor informa lo que ocurre durante el trabajo."""

    def report(self, progress: Progress) -> None:
        """Informa el paso en curso y el avance."""
        ...

    def awaiting_captcha(self) -> None:
        """Informa que el portal pidió un captcha y el trabajo espera a una persona."""
        ...

    def captcha_resolved(self) -> None:
        """Informa que el captcha se resolvió y el trabajo continúa."""
        ...


@runtime_checkable
class StepRecordingReporter(ProgressReporter, Protocol):
    """Reportero que además registra cada paso del ejecutor en la bitácora del trabajo."""

    def record_step(
        self, step_number: int, step_name: str, status: AuditStatus, detail: str
    ) -> None:
        """Registra un paso del ejecutor (número ``pNN``, nombre, estado y detalle)."""
        ...


class JobRunner(Protocol):
    """Ejecuta un trabajo y devuelve el resumen de lo procesado."""

    def run(self, job: DownloadJob, reporter: ProgressReporter, cancel: CancelSignal) -> JobSummary:
        """Ejecuta el trabajo.

        Args:
            job: Trabajo en estado ``RUNNING``; trae la identificación, la clave y el rango.
            reporter: Canal para informar progreso y captcha.
            cancel: Señal de cancelación que el ejecutor consulta entre pasos.

        Returns:
            El resumen de conciliación con lo procesado hasta terminar o hasta cancelar.

        Raises:
            JobFailedError: Si la ejecución falla; lleva el código y el mensaje en español.
        """
        ...
