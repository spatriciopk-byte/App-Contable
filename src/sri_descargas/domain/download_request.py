"""Solicitud de descarga validada: identificación, clave, período, tipos de comprobante y modo.

``DownloadRequest.create`` reúne todas las razones de rechazo en un solo error del dominio, que la
interfaz traduce a ``422 INVALID_PARAMETERS``. Las razones nunca incluyen la clave ni la
identificación recibidas.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import date

from sri_descargas.domain.download_period import DownloadPeriod, resolve_period
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.identification import is_valid_identification
from sri_descargas.domain.job_errors import InvalidDownloadRequestError

_MODES = ", ".join(mode.value for mode in DownloadMode)


def _parse_voucher_types(
    codes: Sequence[str] | None,
) -> tuple[tuple[VoucherType, ...], list[str]]:
    """Convierte los códigos a tipos; devuelve también las razones de rechazo."""
    if not codes:
        return (), ["Debe indicar al menos un tipo de comprobante."]
    reasons: list[str] = []
    if len(set(codes)) != len(codes):
        reasons.append("Los tipos de comprobante no pueden repetirse.")
    known = {t.value: t for t in VoucherType}
    if any(code not in known for code in codes):
        reasons.append("Hay un tipo de comprobante desconocido.")
    return tuple(known[code] for code in codes if code in known), reasons


def _parse_mode(mode: str | None) -> tuple[DownloadMode, list[str]]:
    """Resuelve el modo de descarga (``PENDING`` si falta); distingue mayúsculas."""
    if mode is None:
        return DownloadMode.PENDING, []
    try:
        return DownloadMode(mode), []
    except ValueError:
        return DownloadMode.PENDING, [f"El modo de descarga debe ser {_MODES}."]


def resolve_download_mode(mode: str | None) -> DownloadMode:
    """Resuelve el modo de descarga de una petición (``PENDING`` si falta).

    Raises:
        InvalidDownloadRequestError: Si el modo no es ``PENDING``, ``FAILED_ONLY`` ni ``ALL``.
    """
    resolved, reasons = _parse_mode(mode)
    if reasons:
        raise InvalidDownloadRequestError(tuple(reasons))
    return resolved


def _parse_period(
    date_from: str, date_to: str, today: date
) -> tuple[DownloadPeriod | None, list[str]]:
    """Resuelve el período; si falla, devuelve su razón de rechazo."""
    try:
        return resolve_period(date_from, date_to, today), []
    except InvalidDownloadRequestError as error:
        return None, list(error.reasons)


@dataclass(frozen=True)
class DownloadRequest:
    """Datos validados para crear un trabajo de descarga."""

    identification: str = field(repr=False)
    password: str = field(repr=False)
    period: DownloadPeriod
    voucher_types: tuple[VoucherType, ...]
    download_mode: DownloadMode

    @classmethod
    def create(
        cls,
        *,
        identification: str,
        password: str,
        date_from: str,
        date_to: str,
        voucher_types: Sequence[str] | None,
        download_mode: str | None,
        today: date,
    ) -> "DownloadRequest":
        """Valida los datos de la solicitud y construye la solicitud.

        Args:
            identification: Cédula o RUC del cliente.
            password: Clave del SRI; no se valida más que no esté vacía.
            date_from: Primer día, ``AAAA-MM-DD``.
            date_to: Último día, ``AAAA-MM-DD``.
            voucher_types: Códigos de tipo de comprobante; al menos uno y sin repetidos.
            download_mode: ``PENDING``, ``FAILED_ONLY`` o ``ALL``; ``None`` equivale a ``PENDING``.
            today: Fecha de hoy fijada al aceptar la solicitud.

        Returns:
            La solicitud validada con su rango efectivo.

        Raises:
            InvalidDownloadRequestError: Con todas las razones de rechazo, en español.
        """
        reasons: list[str] = []
        if not is_valid_identification(identification):
            reasons.append("La identificación no es una cédula ni un RUC válidos.")
        if not password:
            reasons.append("La clave del SRI es obligatoria.")
        period, period_reasons = _parse_period(date_from, date_to, today)
        types, type_reasons = _parse_voucher_types(voucher_types)
        mode, mode_reasons = _parse_mode(download_mode)
        reasons += period_reasons + type_reasons + mode_reasons
        if reasons or period is None:
            raise InvalidDownloadRequestError(tuple(reasons))
        return cls(identification, password, period, types, mode)
