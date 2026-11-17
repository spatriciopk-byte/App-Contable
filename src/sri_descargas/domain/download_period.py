"""Período de descarga: validación de fechas, límite de 12 meses y recorte del último día a hoy.

Las reglas se evalúan en el orden de MD-001 y la primera que falla produce el rechazo. El rango
efectivo se fija con la fecha de hoy que recibe, que el llamador resuelve al aceptar la solicitud.
"""

import re
from dataclasses import dataclass
from datetime import date

from sri_descargas.domain.job_errors import InvalidDownloadRequestError

MAX_MONTHS = 12
_DATE_FORMAT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


@dataclass(frozen=True)
class DownloadPeriod:
    """Rango solicitado y rango efectivo que procesa el trabajo."""

    date_from: date
    date_to: date
    effective_date_from: date
    effective_date_to: date


def _parse_date(text: str) -> date | None:
    """Convierte ``AAAA-MM-DD`` a fecha; devuelve ``None`` si el formato o el calendario fallan."""
    if not _DATE_FORMAT.fullmatch(text):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def _months_spanned(start: date, end: date) -> int:
    """Cuenta los meses calendario que abarca el rango, contando el primero y el último."""
    return (end.year - start.year) * 12 + end.month - start.month + 1


def _first_failure(start: date, end: date, today: date) -> str | None:
    """Devuelve la primera regla del período que falla, o ``None`` si todas se cumplen."""
    if start > end:
        return "La fecha inicial es posterior a la fecha final."
    if start > today:
        return "La fecha inicial es posterior a hoy."
    if (end.year, end.month) > (today.year, today.month):
        return "El mes de la fecha final es futuro."
    if _months_spanned(start, end) > MAX_MONTHS:
        return f"El período no puede abarcar más de {MAX_MONTHS} meses."
    return None


def resolve_period(date_from: str, date_to: str, today: date) -> DownloadPeriod:
    """Valida el período solicitado y resuelve su rango efectivo.

    Args:
        date_from: Primer día, ``AAAA-MM-DD``.
        date_to: Último día, ``AAAA-MM-DD``.
        today: Fecha de hoy fijada al aceptar la solicitud.

    Returns:
        El período con el rango efectivo: ``date_to`` recortado a hoy si cae en el mes actual.

    Raises:
        InvalidDownloadRequestError: Con la primera regla del período que no se cumple.
    """
    start, end = _parse_date(date_from), _parse_date(date_to)
    if start is None or end is None:
        raise InvalidDownloadRequestError(
            ("Las fechas deben tener el formato AAAA-MM-DD y existir en el calendario.",)
        )
    failure = _first_failure(start, end, today)
    if failure is not None:
        raise InvalidDownloadRequestError((failure,))
    return DownloadPeriod(
        date_from=start, date_to=end, effective_date_from=start, effective_date_to=min(end, today)
    )
