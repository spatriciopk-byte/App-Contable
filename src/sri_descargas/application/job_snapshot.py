"""Foto de un trabajo de descarga y de su progreso calculado en el momento de consultarlo."""

from dataclasses import dataclass

from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.job_models import Progress


@dataclass(frozen=True)
class JobSnapshot:
    """Trabajo y su progreso con los tiempos y porcentajes ya calculados.

    Attributes:
        job: Trabajo consultado.
        progress: Progreso derivado al momento de la consulta.
    """

    job: DownloadJob
    progress: Progress
