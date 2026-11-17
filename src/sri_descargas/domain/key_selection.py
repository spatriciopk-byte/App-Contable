"""Selección de las claves que se consultan según el modo de descarga y lo ya resuelto.

Cada modo es una entrada de una tabla con los estados que se vuelven a consultar (``None`` es una
clave nueva): agregar un modo es agregar una entrada. Las claves ``INVALID`` no están en ninguna
regla, así que nunca se consultan, y una clave repetida se toma una sola vez (BR-02).
"""

from collections.abc import Iterable, Mapping

from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus

# Estados que cada modo consulta; ``None`` es una clave que el cliente nunca había registrado
SELECTION_RULES: dict[DownloadMode, frozenset[KeyFinalStatus | None]] = {
    DownloadMode.PENDING: frozenset({None, KeyFinalStatus.MISSING}),
    DownloadMode.FAILED_ONLY: frozenset({KeyFinalStatus.MISSING, KeyFinalStatus.NOT_AUTHORIZED}),
    DownloadMode.ALL: frozenset(
        {
            None,
            KeyFinalStatus.DOWNLOADED,
            KeyFinalStatus.MISSING,
            KeyFinalStatus.NOT_AUTHORIZED,
        }
    ),
}


def select_keys(
    access_keys: Iterable[str],
    states: Mapping[str, KeyFinalStatus],
    mode: DownloadMode,
) -> tuple[str, ...]:
    """Devuelve las claves que el modo manda consultar, sin repetidas y en el orden recibido.

    Args:
        access_keys: Claves válidas del listado.
        states: Estado ya registrado de las claves del cliente; las ausentes son nuevas.
        mode: Modo de descarga del trabajo.

    Returns:
        Las claves a consultar al web service.
    """
    eligible = SELECTION_RULES[mode]
    selected = dict.fromkeys(key for key in access_keys if states.get(key) in eligible)
    return tuple(selected)
