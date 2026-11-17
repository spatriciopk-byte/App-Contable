"""Ejecutor simulado de trabajos: recorre los pasos con progreso de prueba, sin tocar el SRI.

Sirve para probar la API (por ejemplo desde Postman) mientras no exista la descarga real, que se
conecta por el mismo puerto ``JobRunner`` sin modificar los endpoints ni el ciclo de vida.
"""

import time
from collections.abc import Callable
from dataclasses import replace

from sri_descargas.application.ports.job_runner import CancelSignal, ProgressReporter
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_models import JobSummary, KeyTotals, NotDownloadedKey, Progress

_PREPARATION_STEPS = (
    (ProgressStep.LOGGING_IN, "Iniciando sesión (simulado)."),
    (ProgressStep.FETCHING_LISTINGS, "Consultando los listados (simulado)."),
)


class SimulatedJobRunner:
    """Simula una descarga de ``keys`` claves con una pausa de ``tick_seconds`` por paso."""

    def __init__(
        self,
        keys: int = 20,
        tick_seconds: float = 1.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        """Configura la cantidad de claves simuladas, la pausa por paso y la función de espera."""
        self._keys = keys
        self._tick_seconds = tick_seconds
        self._sleep = sleep

    def run(self, job: DownloadJob, reporter: ProgressReporter, cancel: CancelSignal) -> JobSummary:
        """Recorre los pasos informando el avance; se detiene si se pide cancelar.

        Un reintento no inicia sesión en el portal: consulta solo las claves que se le indican.
        """
        keys = self._keys_of(job)
        steps = () if job.kind is JobKind.RETRY else _PREPARATION_STEPS
        for step, message in steps:
            if cancel.is_set():
                return self._summary(keys, 0)
            reporter.report(Progress.initial().with_step(step, message))
            self._sleep(self._tick_seconds)
        month = job.effective_date_from.strftime("%Y-%m")
        done = 0
        for done in range(1, len(keys) + 1):
            if cancel.is_set():
                done -= 1
                break
            reporter.report(self._downloading(job, month, done, len(keys)))
            self._sleep(self._tick_seconds)
        reporter.report(
            Progress.initial().with_step(
                ProgressStep.GENERATING_OUTPUTS, "Generando archivos (simulado)."
            )
        )
        return self._summary(keys, done)

    def _keys_of(self, job: DownloadJob) -> tuple[str, ...]:
        """Claves que procesa el trabajo: las del reintento o ``keys`` claves ficticias."""
        if job.kind is JobKind.RETRY:
            return job.keys_to_query
        return tuple(f"{number:049d}" for number in range(1, self._keys + 1))

    def _downloading(self, job: DownloadJob, month: str, done: int, total: int) -> Progress:
        """Progreso de la descarga de XML con ``done`` claves procesadas."""
        base = Progress.initial().with_step(
            ProgressStep.DOWNLOADING_XML, f"Descargando XML de {month} (simulado)."
        )
        return replace(
            base,
            current_month=month,
            current_day=job.effective_date_from,
            downloaded=done,
            total=total,
            remaining=total - done,
        )

    def _summary(self, keys: tuple[str, ...], done: int) -> JobSummary:
        """Resumen de lo procesado: las claves restantes quedan como faltantes."""
        pending = tuple(
            NotDownloadedKey(
                access_key=key,
                voucher_type=None,
                issue_date=None,
                status=KeyFinalStatus.MISSING,
                reason="La descarga se detuvo antes de procesar la clave (simulado).",
                sri_message=None,
                attempts=0,
            )
            for key in keys[done:]
        )
        totals = KeyTotals(
            listed=len(keys),
            invalid=0,
            valid=len(keys),
            downloaded=done,
            not_authorized=0,
            missing=len(pending),
        )
        return JobSummary(totals=totals, not_downloaded=pending, outputs=())
