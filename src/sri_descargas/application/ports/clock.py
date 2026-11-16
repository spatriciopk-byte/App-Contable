"""Puerto Clock: hora y fecha de hoy inyectables para fijar el rango efectivo y medir tiempos."""

from datetime import date, datetime
from typing import Protocol


class Clock(Protocol):
    """Reloj del motor; en las pruebas se sustituye por uno fijo."""

    def now(self) -> datetime:
        """Devuelve el momento actual con la zona horaria local."""
        ...

    def today(self) -> date:
        """Devuelve la fecha de hoy en la zona horaria local."""
        ...
