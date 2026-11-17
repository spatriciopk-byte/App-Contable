"""Ejecutor simulado de trabajos: recorre los pasos con progreso de prueba, sin tocar el SRI.

Sirve para probar la API (por ejemplo desde Postman) mientras no exista la descarga real, que se
conecta por el mismo puerto ``JobRunner`` sin modificar los endpoints ni el ciclo de vida.
"""

import time
from collections.abc import Callable
from dataclasses import replace

from sri_descargas.application.ports.job_runner import CancelSignal, ProgressReporter
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_models import JobSummary, KeyTotals, Progress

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
        """Recorre los pasos informando el avance; se detiene si se pide cancelar."""
        for step, message in _PREPARATION_STEPS:
            if cancel.is_set():
                return self._summary(0)
            reporter.report(Progress.initial().with_step(step, message))
            self._sleep(self._tick_seconds)
        month = job.effective_date_from.strftime("%Y-%m")
        done = 0
        for done in range(1, self._keys + 1):
            if cancel.is_set():
                done -= 1
                break
            reporter.report(self._downloading(job, month, done))
            self._sleep(self._tick_seconds)
        reporter.report(
            Progress.initial().with_step(
                ProgressStep.GENERATING_OUTPUTS, "Generando archivos (simulado)."
            )
        )
        return self._summary(done)

    def _downloading(self, job: DownloadJob, month: str, done: int) -> Progress:
        """Progreso de la descarga de XML con ``done`` claves procesadas."""
        base = Progress.initial().with_step(
            ProgressStep.DOWNLOADING_XML, f"Descargando XML de {month} (simulado)."
        )
        return replace(
            base,
            current_month=month,
            current_day=job.effective_date_from,
            downloaded=done,
            total=self._keys,
            remaining=self._keys - done,
        )

    def _summary(self, done: int) -> JobSummary:
        """Resumen de lo procesado: las claves restantes quedan como faltantes."""
        totals = KeyTotals(
            listed=self._keys,
            invalid=0,
            valid=self._keys,
            downloaded=done,
            not_authorized=0,
            missing=self._keys - done,
        )
        return JobSummary(totals=totals, not_downloaded=(), outputs=())
