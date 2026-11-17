"""Dobles de prueba compartidos: reloj fijo, ejecutor simulado y programador síncrono."""

import threading
from datetime import UTC, date, datetime, timedelta

from sri_descargas.application.ports.job_runner import CancelSignal, ProgressReporter
from sri_descargas.domain.audit_event import AuditEvent
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.run_result_enum import RunResult
from sri_descargas.domain.job_models import JobSummary, KeyTotals

START = datetime(2026, 11, 16, 9, 0, tzinfo=UTC)
PASSWORD = "Cl4ve-F1ctic1a"  # pragma: allowlist secret


class FixedClock:
    """Reloj controlado por la prueba: ``now`` avanza solo cuando la prueba lo pide."""

    def __init__(self, now: datetime = START, today: date = date(2026, 11, 16)) -> None:
        """Fija el momento y la fecha de hoy iniciales."""
        self._now = now
        self._today = today

    def now(self) -> datetime:
        return self._now

    def today(self) -> date:
        return self._today

    def set_today(self, today: date) -> None:
        self._today = today

    def advance(self, seconds: int) -> None:
        self._now += timedelta(seconds=seconds)


class RecordingScheduler:
    """Programador que solo guarda los trabajos que recibe, sin ejecutarlos."""

    def __init__(self) -> None:
        """Empieza sin trabajos programados."""
        self.scheduled: list[DownloadJob] = []
        self.cancelled: list[str] = []
        self.shutdowns = 0

    def schedule(self, job: DownloadJob) -> None:
        self.scheduled.append(job)

    def cancel(self, job_id: str) -> None:
        self.cancelled.append(job_id)

    def shutdown(self) -> None:
        self.shutdowns += 1


def summary(missing: int = 0) -> JobSummary:
    totals = KeyTotals(
        listed=10, invalid=0, valid=10, downloaded=10 - missing, not_authorized=0, missing=missing
    )
    return JobSummary(totals=totals, not_downloaded=(), outputs=())


class ScriptedRunner:
    """Ejecutor simulado: ejecuta un guion con el reportero y devuelve su resumen."""

    def __init__(self, script: object = None, result: JobSummary | None = None) -> None:
        """Recibe un guion opcional (función del trabajo y el reportero) y el resumen a devolver."""
        self._script = script
        self._result = result or summary()
        self.calls: list[tuple[DownloadJob, CancelSignal]] = []

    def run(self, job: DownloadJob, reporter: ProgressReporter, cancel: CancelSignal) -> JobSummary:
        self.calls.append((job, cancel))
        if callable(self._script):
            self._script(job, reporter)
        return self._result


class BlockingRunner:
    """Ejecutor simulado que espera la señal de cancelación y entonces devuelve su resumen."""

    def __init__(self, result: JobSummary | None = None) -> None:
        """Recibe el resumen que devuelve al detenerse."""
        self._result = result or summary()
        self.started = threading.Event()
        self.saw_cancel = False

    def run(self, job: DownloadJob, reporter: ProgressReporter, cancel: CancelSignal) -> JobSummary:
        self.started.set()
        while not cancel.is_set():
            threading.Event().wait(0.005)
        self.saw_cancel = True
        return self._result


class RecordingAuditLog:
    """Bitácora de prueba: guarda las ejecuciones abiertas y cerradas sin escribir archivos."""

    def __init__(self, fail_on_start: bool = False) -> None:
        """Puede simular una bitácora que no puede escribir al abrir la ejecución."""
        self.fail_on_start = fail_on_start
        self.started: list[str] = []
        self.finished: list[tuple[str, RunResult, str | None]] = []
        self.recorded: list[tuple[str, int, str, AuditStatus, str]] = []

    def start_run(self, identification: str) -> str:
        if self.fail_on_start:
            raise OSError("disco lleno")
        self.started.append(identification)
        return "a3f9c2d1"

    def record(
        self, run_id: str, step_number: int, step_name: str, status: AuditStatus, detail: str
    ) -> AuditEvent:
        self.recorded.append((run_id, step_number, step_name, status, detail))
        return AuditEvent(
            timestamp=START,
            run_id=run_id,
            identification="x",
            step_number=step_number,
            step_name=step_name,
            status=status,
            detail=detail,
        )

    def finish_run(self, run_id: str, result: RunResult, last_step: str | None) -> AuditEvent:
        self.finished.append((run_id, result, last_step))
        return AuditEvent(
            timestamp=START,
            run_id=run_id,
            identification="x",
            step_number=None,
            step_name=None,
            status=AuditStatus.END,
            detail="",
            result=result,
        )
