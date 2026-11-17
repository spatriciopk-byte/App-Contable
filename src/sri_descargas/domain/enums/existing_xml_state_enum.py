"""Estado del XML que ya existe en disco para una clave de acceso."""

from enum import StrEnum


class ExistingXmlState(StrEnum):
    """Resultado de revisar el XML que podría existir ya en la carpeta del mes."""

    ABSENT = "ABSENT"
    VALID = "VALID"
    INVALID = "INVALID"
