"""Cálculo del progreso de un trabajo: porcentaje, tiempo transcurrido y tiempo estimado (MD-003).

El ejecutor informa lo que sabe (paso, mes y día, descargadas, total y faltantes); aquí se derivan
el porcentaje, el tiempo transcurrido y la estimación al momento de consultar, sin usar datos de
ejecuciones anteriores.
"""

import math
from dataclasses import replace
from datetime import datetime

from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_models import Progress

# Con menos claves procesadas el ritmo no es fiable y la estimación es nula (MD-003)
MIN_PROCESSED_FOR_ESTIMATE = 5
_FULL = 100


def _elapsed_seconds(job: DownloadJob, now: datetime) -> int | None:
    """Segundos desde el inicio; queda fijo al terminar y es nulo si nunca empezó."""
    if job.started_at is None:
        return None
    end = job.finished_at or now
    return max(0, int((end - job.started_at).total_seconds()))


def _remaining(job: DownloadJob) -> int | None:
    """Faltantes por procesar: un trabajo completado ya procesó todas sus claves."""
    progress = job.progress
    if job.status is JobStatus.COMPLETED and progress.total is not None:
        return 0
    return progress.remaining


def _percentage(job: DownloadJob, remaining: int | None) -> int:
    """Porcentaje de claves procesadas, como piso entero."""
    progress = job.progress
    if job.status is JobStatus.COMPLETED:
        return _FULL
    if progress.total is None:
        return 0
    if progress.total == 0:
        return _FULL
    pending = progress.total if remaining is None else remaining
    return (progress.total - pending) * _FULL // progress.total


def _estimated_remaining_seconds(
    job: DownloadJob, remaining: int | None, now: datetime
) -> int | None:
    """Segundos estimados con el ritmo del propio trabajo en ``DOWNLOADING_XML``."""
    progress = job.progress
    if progress.step is ProgressStep.FINISHED:
        return 0
    started = job.downloading_started_at
    if (
        progress.step is not ProgressStep.DOWNLOADING_XML
        or progress.total is None
        or remaining is None
        or started is None
    ):
        return None
    processed = progress.total - remaining
    seconds = ((job.finished_at or now) - started).total_seconds()
    if processed < MIN_PROCESSED_FOR_ESTIMATE or seconds <= 0:
        return None
    return math.ceil(remaining * seconds / processed)


def compute_progress(job: DownloadJob, now: datetime) -> Progress:
    """Devuelve el progreso del trabajo con los valores derivados al momento ``now``.

    Args:
        job: Trabajo cuyo progreso se informa.
        now: Momento de la consulta.

    Returns:
        El progreso que informó el ejecutor con ``remaining``, ``percentage``,
        ``elapsed_seconds`` y ``estimated_remaining_seconds`` calculados.
    """
    remaining = _remaining(job)
    return replace(
        job.progress,
        remaining=remaining,
        percentage=_percentage(job, remaining),
        elapsed_seconds=_elapsed_seconds(job, now),
        estimated_remaining_seconds=_estimated_remaining_seconds(job, remaining, now),
    )
