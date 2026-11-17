"""Valores del trabajo de descarga: progreso, resumen de conciliación y error de ejecución."""

from dataclasses import dataclass, replace
from datetime import date

from sri_descargas.domain.enums.error_code_enum import ErrorCode
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep


@dataclass(frozen=True)
class Progress:
    """Paso en curso y avance de la descarga (MD-003)."""

    step: ProgressStep
    message: str
    current_month: str | None
    current_day: date | None
    downloaded: int
    total: int | None
    remaining: int | None
    percentage: int
    elapsed_seconds: int | None
    estimated_remaining_seconds: int | None

    @classmethod
    def initial(cls) -> "Progress":
        """Devuelve el progreso de un trabajo recién creado: en espera y en cero."""
        return cls(
            step=ProgressStep.WAITING,
            message="El trabajo está en cola.",
            current_month=None,
            current_day=None,
            downloaded=0,
            total=None,
            remaining=None,
            percentage=0,
            elapsed_seconds=None,
            estimated_remaining_seconds=None,
        )

    def with_step(self, step: ProgressStep, message: str) -> "Progress":
        """Devuelve una copia en otro paso con su mensaje, conservando el resto del avance."""
        return replace(self, step=step, message=message)


@dataclass(frozen=True)
class KeyTotals:
    """Conteo de claves por estado final del trabajo (MD-004)."""

    listed: int
    invalid: int
    valid: int
    downloaded: int
    not_authorized: int
    missing: int
    outside_requested_period: int = 0


@dataclass(frozen=True)
class SriMessage:
    """Mensaje que devolvió el SRI, con sus textos literales (MD-005)."""

    identifier: str
    message: str
    additional_info: str | None


@dataclass(frozen=True)
class NotDownloadedKey:
    """Clave que no quedó en ``DESCARGADO``, con su estado y motivo (MD-005)."""

    access_key: str
    voucher_type: str | None
    issue_date: date | None
    status: KeyFinalStatus
    reason: str | None
    sri_message: SriMessage | None
    attempts: int


@dataclass(frozen=True)
class OutputFolder:
    """Carpeta de salida de un mes de emisión y su Excel (MD-004)."""

    month: str
    directory: str
    excel_file: str | None


@dataclass(frozen=True)
class JobSummary:
    """Resumen de conciliación de un trabajo terminado (MD-004)."""

    totals: KeyTotals
    not_downloaded: tuple[NotDownloadedKey, ...]
    outputs: tuple[OutputFolder, ...]

    @classmethod
    def empty(cls) -> "JobSummary":
        """Devuelve el resumen de lo procesado cuando no se llegó a procesar ninguna clave."""
        totals = KeyTotals(listed=0, invalid=0, valid=0, downloaded=0, not_authorized=0, missing=0)
        return cls(totals=totals, not_downloaded=(), outputs=())


@dataclass(frozen=True)
class JobError:
    """Error de ejecución de un trabajo ``FAILED``; el mensaje está en español."""

    code: ErrorCode
    message: str
