"""Caso de uso DownloadFromListing: de las claves del listado al resumen de conciliación.

Es el tramo posterior al listado y lo comparten el trabajo de descarga del portal y el que parte de
un listado subido: registra las claves inválidas, selecciona las claves según el modo, las descarga
por el web service guardando su estado y avance en cuanto terminan, y concilia lo resuelto. No abre
el portal ni conoce credenciales. Ante una cancelación o un error de escritura, lo ya descargado
queda ``DESCARGADO`` y el error lleva el resumen parcial.
"""

import threading
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path

from sri_descargas.application.ports.job_runner import (
    CancelSignal,
    ProgressReporter,
    StepRecorder,
    StepRecordingReporter,
)
from sri_descargas.application.ports.key_state_repository import KeyStateRepository
from sri_descargas.application.use_cases.download_voucher_xml import DownloadVoucherXml, KeyResult
from sri_descargas.domain.access_key import issue_date, issue_month, voucher_type_code
from sri_descargas.domain.download_job import DownloadJob
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.job_kind_enum import JobKind
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.enums.progress_step_enum import ProgressStep
from sri_descargas.domain.job_errors import JobFailedError
from sri_descargas.domain.job_models import JobSummary, NotDownloadedKey, OutputFolder, Progress
from sri_descargas.domain.key_selection import select_keys
from sri_descargas.domain.reconciliation import reconcile

_DOWNLOAD_STEP = (5, "descarga-xml")
_RECONCILIATION_STEP = (6, "conciliacion")
_RESOLVED_STATES = frozenset(
    {KeyFinalStatus.DOWNLOADED, KeyFinalStatus.NOT_AUTHORIZED, KeyFinalStatus.MISSING}
)


class DownloadFromListing:
    """Descarga y concilia las claves de un listado, sea cual sea su origen."""

    def __init__(
        self,
        download: DownloadVoucherXml,
        key_states: KeyStateRepository,
        month_directory: Callable[[str, str], Path],
    ) -> None:
        """Recibe el descargador, el estado de las claves y cómo ubicar la carpeta de un mes.

        Args:
            download: Descargador del XML de cada clave.
            key_states: Estado de las claves por cliente, para reanudar sin duplicar.
            month_directory: Devuelve la carpeta de un mes a partir de la identificación del
                cliente y el mes ``AAAA-MM``.
        """
        self._download = download
        self._key_states = key_states
        self._month_directory = month_directory

    def execute(
        self,
        job: DownloadJob,
        valid: Sequence[str],
        invalid: Sequence[NotDownloadedKey],
        reporter: ProgressReporter,
        cancel: CancelSignal,
    ) -> JobSummary:
        """Registra las inválidas, descarga las claves que el modo selecciona y devuelve el resumen.

        Args:
            job: Trabajo en curso; aporta cliente, modo, rango y tipo.
            valid: Claves válidas del listado, en el orden recibido.
            invalid: Claves inválidas del listado, con estado ``INVALID``.
            reporter: Canal para informar el avance y, si lo permite, los pasos de la bitácora.
            cancel: Señal de cancelación; al activarse no se toman más claves.

        Returns:
            El resumen de conciliación; con una cancelación los totales no tienen que cuadrar.

        Raises:
            JobFailedError: Si el disco no permite escribir o el web service falla; lleva el
                resumen de lo procesado hasta ese momento.
        """
        record = reporter.record_step if isinstance(reporter, StepRecordingReporter) else None
        for entry in invalid:
            self._key_states.record_state(
                job.identification, entry.access_key, KeyFinalStatus.INVALID
            )
        states = self._key_states.states_for(job.identification)
        selected = (
            tuple(dict.fromkeys(valid))
            if job.kind is JobKind.RETRY
            else select_keys(
                valid,
                self._without_missing_xml(job.identification, valid, states),
                job.download_mode,
            )
        )
        if selected and not cancel.is_set():
            try:
                self._download_keys(job, selected, reporter, cancel, record)
            except JobFailedError as error:
                error.summary = self._summarize(job, valid, invalid, reporter, False, record)
                raise
        return self._summarize(job, valid, invalid, reporter, not cancel.is_set(), record)

    def _without_missing_xml(
        self, identification: str, valid: Sequence[str], states: Mapping[str, KeyFinalStatus]
    ) -> Mapping[str, KeyFinalStatus]:
        """Quita el estado ``DESCARGADO`` de las claves cuyo XML ya no está en disco.

        El estado vive en memoria y el XML en disco puede haberse borrado: una clave sin su XML
        válido se trata como nueva, de modo que ``PENDING`` y ``ALL`` la descargan otra vez.
        """
        stale = {
            key
            for key in dict.fromkeys(valid)
            if states.get(key) is KeyFinalStatus.DOWNLOADED
            and not self._download.has_valid_xml(identification, key)
        }
        return {key: status for key, status in states.items() if key not in stale}

    def _download_keys(
        self,
        job: DownloadJob,
        selected: Sequence[str],
        reporter: ProgressReporter,
        cancel: CancelSignal,
        record: StepRecorder | None,
    ) -> None:
        """Descarga las claves guardando su estado y su avance en cuanto terminan."""
        total = len(selected)
        base = Progress.initial().with_step(
            ProgressStep.DOWNLOADING_XML, f"Descargando {total} comprobantes."
        )
        reporter.report(replace(base, downloaded=0, total=total, remaining=total))
        self._notify(record, _DOWNLOAD_STEP, AuditStatus.START, f"{total} claves por descargar.")
        lock = threading.Lock()
        counts = {"processed": 0, "downloaded": 0}

        def on_result(result: KeyResult) -> None:
            self._save_result(job.identification, result)
            with lock:
                counts["processed"] += 1
                counts["downloaded"] += 1 if result.downloaded else 0
                progress = replace(
                    base,
                    current_month=issue_month(result.access_key),
                    current_day=issue_date(result.access_key),
                    downloaded=counts["downloaded"],
                    total=total,
                    remaining=total - counts["processed"],
                )
                reporter.report(progress)

        try:
            self._download.execute_all(job.job_id, job.identification, selected, cancel, on_result)
        except JobFailedError as error:
            self._notify(record, _DOWNLOAD_STEP, AuditStatus.ERROR, error.message)
            raise
        self._notify(
            record,
            _DOWNLOAD_STEP,
            AuditStatus.OK,
            f"{counts['downloaded']} de {total} claves descargadas.",
        )

    def _save_result(self, identification: str, result: KeyResult) -> None:
        """Guarda el estado final de la clave y, si no se descargó, su detalle."""
        if result.downloaded or result.not_downloaded is None:
            self._key_states.record_state(
                identification, result.access_key, KeyFinalStatus.DOWNLOADED
            )
            return
        self._key_states.record_detail(identification, result.not_downloaded)
        self._key_states.record_state(
            identification, result.access_key, result.not_downloaded.status
        )

    def _summarize(
        self,
        job: DownloadJob,
        valid: Sequence[str],
        invalid: Sequence[NotDownloadedKey],
        reporter: ProgressReporter,
        complete: bool,
        record: StepRecorder | None,
    ) -> JobSummary:
        """Concilia lo resuelto de las claves del trabajo y arma el resumen.

        Con ``complete`` falso (trabajo cancelado o fallido) las claves a las que no se llegó no
        se cuentan y los totales no tienen que cuadrar.
        """
        reporter.report(
            Progress.initial().with_step(ProgressStep.GENERATING_OUTPUTS, "Conciliando los datos.")
        )
        identification = job.identification
        states = self._key_states.states_for(identification)
        details = self._key_states.details_for(identification)
        resolved = [key for key in dict.fromkeys(valid) if states.get(key) in _RESOLVED_STATES]
        downloaded = {key for key in resolved if states[key] is KeyFinalStatus.DOWNLOADED}
        not_downloaded = [
            details.get(key) or _bare_detail(key, states[key])
            for key in resolved
            if key not in downloaded
        ]
        months = sorted({issue_month(key) for key in downloaded})
        outputs = [
            OutputFolder(month, str(self._month_directory(identification, month)), None)
            for month in months
        ]
        summary = reconcile(
            resolved,
            invalid,
            downloaded,
            not_downloaded,
            job.effective_date_from,
            job.effective_date_to,
            outputs,
            complete=complete,
        )
        totals = summary.totals
        self._notify(
            record,
            _RECONCILIATION_STEP,
            AuditStatus.OK,
            f"{totals.downloaded} descargadas, {totals.not_authorized} no autorizadas, "
            f"{totals.missing} faltantes, {totals.invalid} inválidas de {totals.listed} claves.",
        )
        return summary

    @staticmethod
    def _notify(
        record: StepRecorder | None, step: tuple[int, str], status: AuditStatus, detail: str
    ) -> None:
        """Registra un paso en la bitácora, si el reportero lo permite."""
        if record is not None:
            record(step[0], step[1], status, detail)


def _bare_detail(access_key: str, status: KeyFinalStatus) -> NotDownloadedKey:
    """Detalle mínimo de una clave no descargada cuyo motivo no se conserva."""
    return NotDownloadedKey(
        access_key=access_key,
        voucher_type=voucher_type_code(access_key),
        issue_date=issue_date(access_key),
        status=status,
        reason=None,
        sri_message=None,
        attempts=0,
    )
