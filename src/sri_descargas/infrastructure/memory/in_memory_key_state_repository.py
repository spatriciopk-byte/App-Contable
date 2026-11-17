"""Estado de las claves de cada cliente y trabajo en memoria, seguro entre hilos."""

from collections.abc import Mapping
from threading import Lock

from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_models import NotDownloadedKey


class InMemoryKeyStateRepository:
    """Guarda el estado de las claves por cliente; la base local lo persistirá más adelante."""

    def __init__(self) -> None:
        """Crea un registro vacío."""
        self._keys: dict[str, tuple[NotDownloadedKey, ...]] = {}
        self._client_states: dict[str, dict[str, KeyFinalStatus]] = {}
        self._client_details: dict[str, dict[str, NotDownloadedKey]] = {}
        self._lock = Lock()

    def record_state(self, identification: str, access_key: str, status: KeyFinalStatus) -> None:
        """Registra el estado final de una clave de un cliente, reemplazando el anterior."""
        with self._lock:
            self._client_states.setdefault(identification, {})[access_key] = status
            if status is KeyFinalStatus.DOWNLOADED:
                self._client_details.get(identification, {}).pop(access_key, None)

    def record_detail(self, identification: str, key: NotDownloadedKey) -> None:
        """Guarda el detalle de una clave no descargada del cliente."""
        with self._lock:
            self._client_details.setdefault(identification, {})[key.access_key] = key

    def details_for(self, identification: str) -> Mapping[str, NotDownloadedKey]:
        """Devuelve una copia del detalle de las claves no descargadas de un cliente."""
        with self._lock:
            return dict(self._client_details.get(identification, {}))

    def state_of(self, identification: str, access_key: str) -> KeyFinalStatus | None:
        """Devuelve el estado de una clave de un cliente, o ``None`` si nunca se registró."""
        with self._lock:
            return self._client_states.get(identification, {}).get(access_key)

    def states_for(self, identification: str) -> Mapping[str, KeyFinalStatus]:
        """Devuelve una copia del estado de todas las claves registradas de un cliente."""
        with self._lock:
            return dict(self._client_states.get(identification, {}))

    def record(self, job_id: str, keys: tuple[NotDownloadedKey, ...]) -> None:
        """Registra las claves que no quedaron descargadas al terminar el trabajo."""
        with self._lock:
            self._keys[job_id] = keys

    def missing_keys(self, job_id: str) -> tuple[NotDownloadedKey, ...]:
        """Devuelve solo las claves ``MISSING`` del trabajo, o nada si no hay registro."""
        with self._lock:
            keys = self._keys.get(job_id, ())
        return tuple(key for key in keys if key.status is KeyFinalStatus.MISSING)
