"""Puerto KeyStateRepository: estado final de las claves de acceso de cada cliente y trabajo."""

from collections.abc import Mapping
from typing import Protocol

from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_models import NotDownloadedKey


class KeyStateRepository(Protocol):
    """Guarda qué quedó resuelto de cada clave de un cliente, para reanudar sin duplicar."""

    def record_state(self, identification: str, access_key: str, status: KeyFinalStatus) -> None:
        """Registra el estado final de una clave de un cliente, reemplazando el anterior.

        Una misma clave se guarda una sola vez por cliente (BR-02).
        """
        ...

    def record_detail(self, identification: str, key: NotDownloadedKey) -> None:
        """Guarda el detalle (motivo y mensaje del SRI) de una clave no descargada del cliente.

        Registrar el estado ``DOWNLOADED`` de esa clave borra su detalle.
        """
        ...

    def details_for(self, identification: str) -> Mapping[str, NotDownloadedKey]:
        """Devuelve una copia del detalle de las claves no descargadas de un cliente."""
        ...

    def state_of(self, identification: str, access_key: str) -> KeyFinalStatus | None:
        """Devuelve el estado de una clave de un cliente, o ``None`` si nunca se registró."""
        ...

    def states_for(self, identification: str) -> Mapping[str, KeyFinalStatus]:
        """Devuelve una copia del estado de todas las claves registradas de un cliente."""
        ...

    def record(self, job_id: str, keys: tuple[NotDownloadedKey, ...]) -> None:
        """Registra las claves que no quedaron descargadas al terminar el trabajo."""
        ...

    def missing_keys(self, job_id: str) -> tuple[NotDownloadedKey, ...]:
        """Devuelve solo las claves en ``MISSING`` (``FALTANTE``) del trabajo.

        Las claves ``DESCARGADO``, ``NO_AUTORIZADO`` o ``INVÁLIDA`` nunca se devuelven, porque no
        deben volver a consultarse (BR-06).
        """
        ...
