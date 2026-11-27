"""Caso de uso FetchVoucherListings: obtiene los listados del período y extrae sus claves.

Recorre el período mes a mes (nunca más allá de hoy) y, para cada tipo habilitado, pide el listado
al puerto ``ListingFetcher``: el mes completo («Todos») si el rango lo cubre entero o termina hoy, y
día por día si el rango del mes es parcial (``days_to_query``). Une las respuestas del mes en un
solo listado, lo conserva y lee sus claves. Cada clave se cuenta en el mes de emisión que indica
ella misma y se registra una sola vez por cliente (BR-02, BR-04); la emitida fuera del rango pedido
se conserva y se informa aparte. Un mes o tipo sin comprobantes se registra con 0 y no es un error.
"""

import calendar
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from sri_descargas.application.ports.clock import Clock
from sri_descargas.application.ports.job_runner import CancelSignal
from sri_descargas.application.ports.listing_fetcher import ListingFetcher
from sri_descargas.application.ports.listing_store import ListingStore
from sri_descargas.domain.access_key import issue_date
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.job_models import NotDownloadedKey
from sri_descargas.domain.voucher_listing import ListedKey, merge_listings, parse_listing


@dataclass(frozen=True)
class ListingOutcome:
    """Resultado de pedir el listado de un tipo y un mes.

    Attributes:
        voucher_type: Tipo de comprobante pedido.
        month: Mes pedido, ``AAAA-MM``.
        row_count: Filas con clave del listado; 0 si no hubo comprobantes.
        stored_at: Dónde quedó el listado original; ``None`` si el portal no devolvió nada.
    """

    voucher_type: VoucherType
    month: str
    row_count: int
    stored_at: Path | None


@dataclass(frozen=True)
class FetchedListings:
    """Claves obtenidas de todos los listados del período.

    Attributes:
        valid_keys: Claves válidas, cada una una sola vez, con su mes de emisión.
        invalid_keys: Claves inválidas con estado ``INVALID``, cada una una sola vez.
        out_of_range: Claves válidas emitidas fuera del rango pedido (se descargan igualmente).
        duplicates: Filas repetidas dentro de un listado o entre listados.
        outcomes: Un resultado por tipo y mes pedidos, con 0 para los vacíos.
    """

    valid_keys: tuple[ListedKey, ...]
    invalid_keys: tuple[NotDownloadedKey, ...]
    out_of_range: tuple[str, ...]
    duplicates: int
    outcomes: tuple[ListingOutcome, ...]


def _months_to_fetch(date_from: date, date_to: date, today: date) -> list[date]:
    """Primer día de cada mes del período, sin pasar del mes en curso.

    El primer día del mes en curso no tiene nada anterior a hoy y el portal rechaza pedirlo.
    """
    last = min(date_to, today)
    months: list[date] = []
    year, month = date_from.year, date_from.month
    while (year, month) <= (last.year, last.month):
        first = date(year, month, 1)
        if not (first == today and today.day == 1):
            months.append(first)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return months


def days_to_query(
    first_day: date, date_from: date, date_to: date, today: date
) -> tuple[int | None, ...]:
    """Días a consultar en un mes: ``(None,)`` para «Todos» o cada día del rango parcial.

    Se pide «Todos» si el rango cubre el mes entero o si termina hoy o después (el SRI aún no
    genera los días posteriores a hoy); en cualquier otro caso,
    cada día entre el inicial y el final.

    Args:
        first_day: Primer día del mes a consultar.
        date_from: Primer día del período.
        date_to: Último día del período.
        today: Fecha actual.

    Returns:
        ``(None,)`` para el mes completo, o los números de día a consultar en orden.
    """
    last_day = calendar.monthrange(first_day.year, first_day.month)[1]
    month_end = first_day.replace(day=last_day)
    start = max(date_from, first_day)
    end = min(date_to, month_end)
    covers_month = start == first_day and end == month_end
    ends_today = date_to >= today and (first_day.year, first_day.month) == (today.year, today.month)
    if covers_month or ends_today:
        return (None,)
    return tuple(range(start.day, end.day + 1))


class FetchVoucherListings:
    """Pide al portal los listados del período y devuelve las claves registradas."""

    def __init__(self, fetcher: ListingFetcher, store: ListingStore, clock: Clock) -> None:
        """Recibe el puerto del portal, dónde conservar los listados y el reloj."""
        self._fetcher = fetcher
        self._store = store
        self._clock = clock

    def execute(
        self,
        identification: str,
        voucher_types: tuple[VoucherType, ...],
        date_from: date,
        date_to: date,
        cancel: CancelSignal | None = None,
    ) -> FetchedListings:
        """Obtiene los listados de cada tipo y mes del período efectivo.

        Args:
            identification: Identificación del cliente, para ubicar sus carpetas.
            voucher_types: Tipos de comprobante pedidos.
            date_from: Primer día efectivo del período.
            date_to: Último día efectivo del período (ya recortado a hoy).
            cancel: Señal de cancelación; al activarse se detiene y devuelve lo obtenido.

        Returns:
            Las claves registradas y el resultado por tipo y mes.

        Raises:
            VoucherTypeNotEnabledError: Si algún tipo no está habilitado; se comprueba antes de
                abrir el portal.
            JobFailedError: Si el portal falla al obtener un listado.
        """
        for voucher_type in voucher_types:
            self._fetcher.ensure_enabled(voucher_type)
        months = _months_to_fetch(date_from, date_to, self._clock.today())
        seen: set[str] = set()
        valid: list[ListedKey] = []
        invalid: list[NotDownloadedKey] = []
        outcomes: list[ListingOutcome] = []
        duplicates = 0
        for voucher_type in voucher_types:
            for first_day in months:
                if cancel is not None and cancel.is_set():
                    return self._result(valid, invalid, outcomes, duplicates, date_from, date_to)
                content = self._fetch_month(voucher_type, first_day, date_from, date_to, cancel)
                month = f"{first_day:%Y-%m}"
                stored = (
                    self._store.save(identification, month, voucher_type, content)
                    if content
                    else None
                )
                parsed = parse_listing(content)
                outcomes.append(ListingOutcome(voucher_type, month, parsed.row_count, stored))
                duplicates += parsed.duplicates
                for key in parsed.valid_keys:
                    if key.access_key in seen:
                        duplicates += 1
                    else:
                        seen.add(key.access_key)
                        valid.append(key)
                for bad in parsed.invalid_keys:
                    if bad.access_key in seen:
                        duplicates += 1
                    else:
                        seen.add(bad.access_key)
                        invalid.append(bad)
        return self._result(valid, invalid, outcomes, duplicates, date_from, date_to)

    def _fetch_month(
        self,
        voucher_type: VoucherType,
        first_day: date,
        date_from: date,
        date_to: date,
        cancel: CancelSignal | None,
    ) -> bytes:
        """Pide los días que corresponden al mes y devuelve sus respuestas unidas en un listado."""
        responses: list[bytes] = []
        for day in days_to_query(first_day, date_from, date_to, self._clock.today()):
            if cancel is not None and cancel.is_set():
                break
            responses.append(
                self._fetcher.fetch(voucher_type, first_day.year, first_day.month, day)
            )
        return merge_listings(responses)

    @staticmethod
    def _result(
        valid: list[ListedKey],
        invalid: list[NotDownloadedKey],
        outcomes: list[ListingOutcome],
        duplicates: int,
        date_from: date,
        date_to: date,
    ) -> FetchedListings:
        """Arma el resultado y separa las claves emitidas fuera del rango pedido."""
        out_of_range = tuple(
            key.access_key
            for key in valid
            if not date_from <= issue_date(key.access_key) <= date_to
        )
        return FetchedListings(
            tuple(valid), tuple(invalid), out_of_range, duplicates, tuple(outcomes)
        )
