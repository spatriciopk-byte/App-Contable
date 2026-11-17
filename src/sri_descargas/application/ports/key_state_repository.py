"""Puerto KeyStateRepository: estado final de las claves de acceso de cada trabajo."""

from typing import Protocol

from sri_descargas.domain.job_models import NotDownloadedKey


class KeyStateRepository(Protocol):
    """Consulta las claves que quedaron sin descargar en un trabajo terminado."""

    def record(self, job_id: str, keys: tuple[NotDownloadedKey, ...]) -> None:
        """Registra las claves que no quedaron descargadas al terminar el trabajo."""
        ...

    def missing_keys(self, job_id: str) -> tuple[NotDownloadedKey, ...]:
        """Devuelve solo las claves en ``MISSING`` (``FALTANTE``) del trabajo.

        Las claves ``DESCARGADO``, ``NO_AUTORIZADO`` o ``INVÁLIDA`` nunca se devuelven, porque no
        deben volver a consultarse (BR-06).
        """
        ...
