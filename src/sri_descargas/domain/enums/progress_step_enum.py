"""Pasos que recorre un trabajo mientras descarga (MD-003)."""

from enum import StrEnum


class ProgressStep(StrEnum):
    """Paso en curso del trabajo; avanza en el orden de declaración."""

    WAITING = "WAITING"
    LOGGING_IN = "LOGGING_IN"
    FETCHING_LISTINGS = "FETCHING_LISTINGS"
    DOWNLOADING_XML = "DOWNLOADING_XML"
    GENERATING_OUTPUTS = "GENERATING_OUTPUTS"
    FINISHED = "FINISHED"
