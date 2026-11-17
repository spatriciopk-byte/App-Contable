"""Reloj real del equipo, con la zona horaria local."""

from datetime import date, datetime


class SystemClock:
    """Devuelve la fecha y la hora locales del equipo donde corre el motor."""

    def now(self) -> datetime:
        """Devuelve el momento actual con la zona horaria local."""
        return datetime.now().astimezone()

    def today(self) -> date:
        """Devuelve la fecha de hoy en la zona horaria local."""
        return self.now().date()
