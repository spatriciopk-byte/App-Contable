"""Comprobación de que una carpeta de destino o de logs se puede crear y escribir al arrancar."""

import tempfile
from pathlib import Path


class StorageDirectoryError(ValueError):
    """Una carpeta configurada no se puede crear o escribir; el mensaje está en español."""


def ensure_writable_directory(path: Path, option: str) -> None:
    """Crea la carpeta si no existe y comprueba que se puede escribir en ella.

    La prueba de escritura crea y borra un archivo temporal; no deja residuos.

    Args:
        path: Carpeta configurada.
        option: Argumento y variable de entorno con los que se puede cambiar la carpeta, para
            nombrarlos en el mensaje (por ejemplo ``--output-dir o SRI_DESCARGAS_OUTPUT_DIR``).

    Raises:
        StorageDirectoryError: Si la carpeta no se puede crear, no es una carpeta o no admite
            escritura.
    """
    try:
        path.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=path):
            pass
    except OSError as error:
        raise StorageDirectoryError(
            f"No se puede crear o escribir en la carpeta {path}. Elija otra con {option}."
        ) from error
