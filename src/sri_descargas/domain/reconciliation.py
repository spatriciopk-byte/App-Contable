"""Conciliación del trabajo: totales por estado de clave, no descargadas y fuera del rango pedido.

Cada clave válida del listado termina en un solo estado, así que en un trabajo ``COMPLETED``
descargadas + no autorizadas + faltantes igualan las claves válidas (NFR-002); si no cuadran es un
error de programación y se informa. En un trabajo detenido (cancelado o fallido) las claves a las
que no se llegó no se cuentan en ningún estado.
"""

from collections.abc import Collection, Sequence
from datetime import date

from sri_descargas.domain.access_key import issue_date
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_models import JobSummary, KeyTotals, NotDownloadedKey, OutputFolder


class ReconciliationError(ValueError):
    """Los estados de las claves no cuadran con las claves válidas del listado."""


def _outside_range(valid_keys: Sequence[str], date_from: date, date_to: date) -> int:
    """Cuenta las claves válidas cuyo mes de emisión cae fuera del rango pedido (BR-04)."""
    return sum(1 for key in valid_keys if not date_from <= issue_date(key) <= date_to)


def reconcile(
    valid_keys: Sequence[str],
    invalid_keys: Sequence[NotDownloadedKey],
    downloaded: Collection[str],
    not_downloaded: Sequence[NotDownloadedKey],
    date_from: date,
    date_to: date,
    outputs: Sequence[OutputFolder] = (),
    complete: bool = True,
) -> JobSummary:
    """Construye el resumen del trabajo.

    Args:
        valid_keys: Claves válidas de los listados (las repetidas se cuentan una vez).
        invalid_keys: Claves inválidas, con estado ``INVALID``.
        downloaded: Claves con su XML guardado, incluidas las de ejecuciones anteriores.
        not_downloaded: Claves válidas en ``NOT_AUTHORIZED`` o ``MISSING``, con su motivo y el
            mensaje del SRI; las que no figuran en ``valid_keys`` se ignoran.
        date_from: Primer día del rango efectivo pedido.
        date_to: Último día del rango efectivo pedido.
        outputs: Carpetas de salida por mes, si ya existen.
        complete: ``True`` si el trabajo llegó a procesar todas las claves; entonces los totales
            deben cuadrar.

    Returns:
        El resumen de conciliación.

    Raises:
        ReconciliationError: Si una clave figura como descargada y como no descargada, o si en un
            trabajo completo los totales no cuadran.
    """
    valid = list(dict.fromkeys(valid_keys))
    valid_set = set(valid)
    by_key = {entry.access_key: entry for entry in not_downloaded if entry.access_key in valid_set}
    pending = tuple(by_key.values())
    downloaded_keys = valid_set & set(downloaded)
    if downloaded_keys & by_key.keys():
        raise ReconciliationError(
            "Una clave figura como descargada y como no descargada: contradicción."
        )
    invalid = tuple({entry.access_key: entry for entry in invalid_keys}.values())
    not_authorized = sum(1 for e in pending if e.status is KeyFinalStatus.NOT_AUTHORIZED)
    missing = sum(1 for e in pending if e.status is KeyFinalStatus.MISSING)
    totals = KeyTotals(
        listed=len(valid) + len(invalid),
        invalid=len(invalid),
        valid=len(valid),
        downloaded=len(downloaded_keys),
        not_authorized=not_authorized,
        missing=missing,
        outside_requested_period=_outside_range(valid, date_from, date_to),
    )
    if complete and totals.downloaded + totals.not_authorized + totals.missing != totals.valid:
        raise ReconciliationError(
            "Los totales no cuadran: descargadas, no autorizadas y faltantes "
            "no suman las claves válidas."
        )
    return JobSummary(totals=totals, not_downloaded=(*pending, *invalid), outputs=tuple(outputs))
