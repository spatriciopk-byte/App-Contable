"""Esquemas de los endpoints de descargas: solicitud (MD-001) y respuestas (MD-002 a MD-005).

Ninguna respuesta incluye la identificación completa, la clave del SRI ni el token. La
identificación solo aparece parcialmente oculta dentro del detalle de un ``409``.
"""

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from sri_descargas.application.job_snapshot import JobSnapshot
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.job_outcome_enum import JobOutcome
from sri_descargas.domain.enums.job_status_enum import JobStatus
from sri_descargas.domain.identification import mask_identification
from sri_descargas.domain.job_models import JobError, JobSummary, Progress


class CreateDownloadRequest(BaseModel):
    """Cuerpo de ``POST /v1/downloads`` (MD-001); un campo desconocido se rechaza con ``422``."""

    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "identification": "1790012345001",
                    "sri_password": "********",
                    "date_from": "2026-01-01",
                    "date_to": "2026-11-30",
                    "voucher_types": ["01", "04", "07"],
                    "download_mode": "PENDING",
                }
            ]
        },
    )

    identification: str = Field(description="Cédula (10 dígitos) o RUC (13, terminado en 001).")
    sri_password: str = Field(
        repr=False,
        description="Clave del SRI del cliente; solo vive en memoria durante el trabajo.",
    )
    date_from: str = Field(description="Primer día de emisión, AAAA-MM-DD (inclusive).")
    date_to: str = Field(description="Último día de emisión, AAAA-MM-DD (inclusive).")
    voucher_types: list[str] = Field(
        description="Códigos de tipo de comprobante: 01, 03, 04, 05, 06 o 07. Al menos uno."
    )
    download_mode: str | None = Field(
        default=None, description="PENDING (por defecto), FAILED_ONLY o ALL."
    )


class CreateDownloadResponse(BaseModel):
    """Respuesta ``202`` de ``POST /v1/downloads``."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "job_id": "3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
                    "status": "QUEUED",
                    "effective_date_from": "2026-01-01",
                    "effective_date_to": "2026-11-16",
                }
            ]
        }
    )

    job_id: str
    status: JobStatus
    effective_date_from: date
    effective_date_to: date


class DownloadJobResponse(BaseModel):
    """Trabajo de descarga con su progreso, resumen y error (MD-002)."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "job_id": "3f1c9b2e-7a4d-4c1e-9b8a-2d6f0e5a1c34",
                    "kind": "DOWNLOAD",
                    "retry_of": None,
                    "status": "RUNNING",
                    "outcome": None,
                    "date_from": "2026-01-01",
                    "date_to": "2026-11-30",
                    "effective_date_from": "2026-01-01",
                    "effective_date_to": "2026-11-16",
                    "voucher_types": ["01", "04", "07"],
                    "download_mode": "PENDING",
                    "created_at": "2026-11-16T09:12:04-05:00",
                    "started_at": "2026-11-16T09:12:05-05:00",
                    "finished_at": None,
                    "progress": {
                        "step": "DOWNLOADING_XML",
                        "message": "Descargando XML de 2026-03",
                        "current_month": "2026-03",
                        "current_day": "2026-03-14",
                        "downloaded": 87,
                        "total": 412,
                        "remaining": 322,
                        "percentage": 21,
                        "elapsed_seconds": 214,
                        "estimated_remaining_seconds": 515,
                    },
                    "summary": None,
                    "error": None,
                }
            ]
        }
    )

    job_id: str
    kind: JobKind
    retry_of: str | None
    status: JobStatus
    outcome: JobOutcome | None
    date_from: date
    date_to: date
    effective_date_from: date
    effective_date_to: date
    voucher_types: list[str]
    download_mode: DownloadMode
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    progress: Progress
    summary: JobSummary | None
    error: JobError | None


def to_job_response(snapshot: JobSnapshot) -> DownloadJobResponse:
    """Convierte un trabajo con su progreso calculado en la respuesta de ``GET``."""
    job = snapshot.job
    return DownloadJobResponse(
        job_id=job.job_id,
        kind=job.kind,
        retry_of=job.retry_of,
        status=job.status,
        outcome=job.outcome,
        date_from=job.date_from,
        date_to=job.date_to,
        effective_date_from=job.effective_date_from,
        effective_date_to=job.effective_date_to,
        voucher_types=list(job.voucher_types),
        download_mode=job.download_mode,
        created_at=job.created_at,
        started_at=job.started_at,
        finished_at=job.finished_at,
        progress=snapshot.progress,
        summary=job.summary,
        error=job.error,
    )


def active_job_details(snapshot: JobSnapshot) -> dict[str, Any]:
    """Construye ``error.details`` de un ``409`` con el avance del trabajo activo (MD-006)."""
    job, progress = snapshot.job, snapshot.progress
    active = {
        "job_id": job.job_id,
        "status": job.status.value,
        "step": progress.step.value,
        "current_month": progress.current_month,
        "current_day": progress.current_day.isoformat() if progress.current_day else None,
        "downloaded": progress.downloaded,
        "total": progress.total,
        "remaining": progress.remaining,
        "percentage": progress.percentage,
        "started_at": job.started_at.isoformat() if job.started_at else None,
        "elapsed_seconds": progress.elapsed_seconds,
        "estimated_remaining_seconds": progress.estimated_remaining_seconds,
        "date_from": job.date_from.isoformat(),
        "date_to": job.date_to.isoformat(),
        "voucher_types": list(job.voucher_types),
        "identification": mask_identification(job.identification),
    }
    return {"active_job": active}
