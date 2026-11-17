"""Puerto ScreenshotCapturer: captura de pantalla del navegador que usa la bitácora en errores."""

from pathlib import Path
from typing import Protocol


class ScreenshotCapturer(Protocol):
    """Toma una captura de lo que muestra el navegador; el adaptador real llega con el portal."""

    def capture(self, destination: Path) -> None:
        """Guarda la captura en ``destination``.

        Raises:
            Exception: Si no se puede capturar (p. ej. el navegador ya se cerró); la bitácora
                registra el motivo sin interrumpir la ejecución.
        """
        ...
