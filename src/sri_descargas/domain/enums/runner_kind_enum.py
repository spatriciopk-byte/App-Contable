"""Ejecutores de trabajos que se pueden elegir en la configuración de arranque."""

from enum import StrEnum


class RunnerKind(StrEnum):
    """Qué ejecutor usa el motor para los trabajos; el valor es el que se escribe en el ambiente."""

    REAL = "real"
    SIMULATED = "simulado"
