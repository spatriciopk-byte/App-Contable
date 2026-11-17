"""Estado de las claves de cada trabajo en memoria, seguro entre hilos."""

from threading import Lock

from sri_descargas.domain.enums.key_final_status_enum import KeyFinalStatus
from sri_descargas.domain.job_models import NotDownloadedKey


class InMemoryKeyStateRepository:
    """Guarda las claves sin descargar por trabajo; la persistencia real llegará después."""

    def __init__(self) -> None:
        """Crea un registro vacío."""
        self._keys: dict[str, tuple[NotDownloadedKey, ...]] = {}
        self._lock = Lock()

    def record(self, job_id: str, keys: tuple[NotDownloadedKey, ...]) -> None:
        """Registra las claves que no quedaron descargadas al terminar el trabajo."""
        with self._lock:
            self._keys[job_id] = keys

    def missing_keys(self, job_id: str) -> tuple[NotDownloadedKey, ...]:
        """Devuelve solo las claves ``MISSING`` del trabajo, o nada si no hay registro."""
        with self._lock:
            keys = self._keys.get(job_id, ())
        return tuple(key for key in keys if key.status is KeyFinalStatus.MISSING)
