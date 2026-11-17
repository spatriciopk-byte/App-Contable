"""Bitácora mensual: escribe cada evento en ``AAAA-MM/bitacora_AAAA-MM.log`` y ``.jsonl``.

El mes lo decide la fecha del evento. Al crearse elimina las carpetas de meses con más de 12 meses
de antigüedad, con su bitácora y sus capturas. Cada ejecución escribe un único evento de fin.
Solo los eventos ``ERROR`` piden una captura de pantalla, que se guarda en ``capturas/`` del mes.
"""

import json
import re
import shutil
import threading
import unicodedata
import uuid
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime
from pathlib import Path, PureWindowsPath

from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.screenshot_capturer import ScreenshotCapturer
from sri_descargas.domain.audit_event import AuditEvent
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.run_result_enum import RunResult

RETENTION_MONTHS = 12
_MONTH_FOLDER = re.compile(r"(\d{4})-(\d{2})")
_SEPARATOR = " | "
_START_DETAIL = "Inicio de la ejecución"
_NO_STEP_DETAIL = "Ningún paso alcanzado"
_LAST_STEP_PREFIX = "Último paso alcanzado: "
_SCREENSHOTS_FOLDER = "capturas"
_NOT_ALPHANUMERIC = re.compile(r"[^a-z0-9]+")
_UNNAMED_STEP = "paso"


def _new_run_id() -> str:
    """Genera un id de ejecución de 8 caracteres hexadecimales."""
    return uuid.uuid4().hex[:8]


def _months(year: int, month: int) -> int:
    """Convierte un año y mes en un número de meses comparable."""
    return year * 12 + month


def _slug(step_name: str) -> str:
    """Paso en minúsculas, sin tildes y con guiones, para el nombre del archivo de captura."""
    plain = unicodedata.normalize("NFKD", step_name).encode("ascii", "ignore").decode("ascii")
    return _NOT_ALPHANUMERIC.sub("-", plain.lower()).strip("-") or _UNNAMED_STEP


def _screenshot_name(event: AuditEvent) -> str:
    """Nombre ``AAAAMMDD-HHMMSS-mmm_<ejecución>_pNN_<paso>.png`` de la captura de un evento."""
    moment = event.timestamp
    stamp = f"{moment:%Y%m%d-%H%M%S}-{moment.microsecond // 1000:03d}"
    step = f"p{event.step_number:02d}_{_slug(event.step_name or '')}"
    return f"{stamp}_{event.run_id}_{step}.png"


def _text_timestamp(moment: datetime) -> str:
    """Formatea la fecha como ``2026-11-13 15:30:12.482 -05:00``."""
    offset = moment.strftime("%z")
    return f"{moment:%Y-%m-%d %H:%M:%S}.{moment.microsecond // 1000:03d} {offset[:3]}:{offset[3:]}"


def _text_line(event: AuditEvent) -> str:
    """Arma la línea de texto del evento en una sola línea."""
    parts = [_text_timestamp(event.timestamp), event.run_id, f"RUC {event.identification}"]
    if event.step_label is not None:
        parts += [event.step_label, event.status.value]
    else:
        parts.append(event.status.value)
        if event.result is not None:
            parts.append(event.result.value)
    parts.append(" ".join(event.detail.splitlines()))
    if event.screenshot_path is not None:
        parts.append(event.screenshot_path)
    return _SEPARATOR.join(parts)


def _json_line(event: AuditEvent) -> str:
    """Arma el objeto JSON del evento con los mismos datos que la línea de texto."""
    record = {
        "timestamp": event.timestamp.isoformat(timespec="milliseconds"),
        "run_id": event.run_id,
        "identification": event.identification,
        "step_number": event.step_number,
        "step_name": event.step_name,
        "status": event.status.value,
        "detail": event.detail,
        "screenshot_path": event.screenshot_path,
        "result": event.result.value if event.result is not None else None,
    }
    return json.dumps(record, ensure_ascii=False)


class MonthlyAuditLog:
    """Implementa ``AuditLog`` escribiendo en la carpeta del mes de cada evento."""

    def __init__(
        self,
        logs_dir: Path,
        clock: Clock,
        run_id_factory: Callable[[], str] = _new_run_id,
        screenshot_capturer: ScreenshotCapturer | None = None,
    ) -> None:
        """Abre la bitácora y elimina los meses fuera de la retención.

        Args:
            logs_dir: Carpeta raíz de los logs; dentro va una carpeta por mes.
            clock: Reloj que fija la fecha de cada evento.
            run_id_factory: Genera el id de cada ejecución; se inyecta para fijarlo en pruebas.
            screenshot_capturer: Toma la captura de los eventos ``ERROR``; sin él no se captura.
        """
        self._logs_dir = logs_dir
        self._clock = clock
        self._run_id_factory = run_id_factory
        self._capturer = screenshot_capturer
        self._runs: dict[str, str] = {}
        self._finished: set[str] = set()
        self._lock = threading.Lock()
        self._purge_expired_months()

    def start_run(self, identification: str) -> str:
        """Abre una ejecución y escribe su evento de inicio."""
        run_id = self._run_id_factory()
        with self._lock:
            self._runs[run_id] = identification
        self._write(self._event(run_id, None, None, AuditStatus.START, _START_DETAIL))
        return run_id

    def record(
        self,
        run_id: str,
        step_number: int,
        step_name: str,
        status: AuditStatus,
        detail: str,
    ) -> AuditEvent:
        """Escribe un evento de un paso; si es ``ERROR`` guarda además la captura del navegador."""
        event = self._event(run_id, step_number, step_name, status, detail)
        if status is AuditStatus.ERROR:
            event = self._with_screenshot(event)
        self._write(event)
        return event

    def finish_run(self, run_id: str, result: RunResult, last_step: str | None) -> AuditEvent:
        """Escribe el evento de fin una sola vez; una segunda llamada devuelve el mismo evento."""
        detail = _NO_STEP_DETAIL if last_step is None else f"{_LAST_STEP_PREFIX}{last_step}"
        event = self._event(run_id, None, None, AuditStatus.END, detail, result)
        with self._lock:
            if run_id in self._finished:
                return event
            self._finished.add(run_id)
        self._write(event)
        return event

    def _event(
        self,
        run_id: str,
        step_number: int | None,
        step_name: str | None,
        status: AuditStatus,
        detail: str,
        result: RunResult | None = None,
    ) -> AuditEvent:
        """Crea el evento con la hora actual y la identificación de la ejecución."""
        with self._lock:
            identification = self._runs[run_id]
        return AuditEvent(
            timestamp=self._clock.now(),
            run_id=run_id,
            identification=identification,
            step_number=step_number,
            step_name=step_name,
            status=status,
            detail=detail,
            result=result,
        )

    def _with_screenshot(self, event: AuditEvent) -> AuditEvent:
        """Toma la captura del evento; si falla, lo deja sin captura y anota el motivo."""
        if self._capturer is None:
            return event
        name = _screenshot_name(event)
        folder = self._logs_dir / f"{event.timestamp:%Y-%m}" / _SCREENSHOTS_FOLDER
        try:
            folder.mkdir(parents=True, exist_ok=True)
            self._capturer.capture(folder / name)
        except Exception as error:  # la captura nunca debe interrumpir la ejecución
            reason = f"{event.detail} (captura no disponible: {type(error).__name__})"
            return replace(event, detail=reason)
        return replace(event, screenshot_path=str(PureWindowsPath(_SCREENSHOTS_FOLDER, name)))

    def _write(self, event: AuditEvent) -> None:
        """Agrega el evento a los dos archivos de la carpeta de su mes."""
        month = f"{event.timestamp:%Y-%m}"
        folder = self._logs_dir / month
        with self._lock:
            folder.mkdir(parents=True, exist_ok=True)
            self._append(folder / f"bitacora_{month}.log", _text_line(event))
            self._append(folder / f"bitacora_{month}.jsonl", _json_line(event))

    @staticmethod
    def _append(path: Path, line: str) -> None:
        """Agrega una línea UTF-8 al final del archivo."""
        with path.open("a", encoding="utf-8", newline="\n") as file:
            file.write(f"{line}\n")

    def _purge_expired_months(self) -> None:
        """Elimina las carpetas de meses con más de ``RETENTION_MONTHS`` meses de antigüedad."""
        if not self._logs_dir.is_dir():
            return
        now = self._clock.now()
        current = _months(now.year, now.month)
        for folder in self._logs_dir.iterdir():
            found = _MONTH_FOLDER.fullmatch(folder.name)
            if folder.is_dir() and found:
                age = current - _months(int(found.group(1)), int(found.group(2)))
                if age > RETENTION_MONTHS:
                    shutil.rmtree(folder)
