"""Captura de pantalla de la página abierta del navegador, para los eventos de error de la bitácora.

La bitácora se crea al arrancar y el navegador solo existe durante un trabajo: el capturador queda
vacío y la sesión le adjunta su página mientras el navegador está abierto.
"""

import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Protocol


class ScreenshotPage(Protocol):
    """Lo mínimo que se necesita de una página para guardar su captura."""

    def screenshot(self, *, path: str) -> object:
        """Guarda la captura de la página en la ruta indicada."""
        ...


class PlaywrightScreenshotCapturer:
    """Implementa ``ScreenshotCapturer`` con la página que la sesión del portal le adjunta."""

    def __init__(self) -> None:
        """Empieza sin página: no hay navegador abierto."""
        self._page: ScreenshotPage | None = None
        self._lock = threading.Lock()

    @contextmanager
    def attached(self, page: ScreenshotPage) -> Iterator[None]:
        """Adjunta la página mientras dure el contexto y la suelta al salir."""
        with self._lock:
            self._page = page
        try:
            yield
        finally:
            with self._lock:
                self._page = None

    def capture(self, destination: Path) -> None:
        """Guarda la captura de la página adjunta.

        Raises:
            RuntimeError: Si no hay un navegador abierto.
        """
        with self._lock:
            page = self._page
        if page is None:
            raise RuntimeError("No hay un navegador abierto para capturar la pantalla.")
        page.screenshot(path=str(destination))
