"""Resultado final de una ejecución del bot; el valor es la etiqueta en español del log."""

from enum import StrEnum


class RunResult(StrEnum):
    """Resultado con el que termina una ejecución, escrito en su evento de fin."""

    SUCCESS = "EXITOSO"
    FAILED = "FALLIDO"
    INTERRUPTED = "INTERRUMPIDO"
