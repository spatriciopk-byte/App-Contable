"""Evento inmutable de la bitácora: qué ocurrió en un paso de una ejecución, sin datos sensibles.

La identificación se oculta aquí, en el único punto donde nace el evento; la clave del SRI y el
token no tienen dónde viajar porque el evento no declara ningún campo para ellos.
"""

import re
from dataclasses import dataclass
from datetime import datetime

from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.run_result_enum import RunResult
from sri_descargas.domain.identification import mask_identification

_RUN_ID_FORMAT = re.compile(r"[0-9a-f]{8}")
_MAX_STEP_NUMBER = 99


@dataclass(frozen=True)
class AuditEvent:
    """Evento de la bitácora de una ejecución del bot.

    Attributes:
        timestamp: Momento del evento, con zona horaria.
        run_id: Id de la ejecución, 8 caracteres hexadecimales en minúsculas.
        identification: Cédula o RUC; se oculta parcialmente al construir el evento.
        step_number: Número del paso (``pNN``), de 0 a 99; ``None`` en inicio y fin de ejecución.
        step_name: Nombre del paso; ``None`` en inicio y fin de ejecución.
        status: Estado del evento.
        detail: Texto descriptivo del evento.
        screenshot_path: Ruta relativa de la captura, si el evento la generó.
        result: Resultado de la ejecución; solo lo lleva el evento de fin.
    """

    timestamp: datetime
    run_id: str
    identification: str
    step_number: int | None
    step_name: str | None
    status: AuditStatus
    detail: str
    screenshot_path: str | None = None
    result: RunResult | None = None

    def __post_init__(self) -> None:
        """Valida el evento y oculta la identificación.

        Raises:
            ValueError: Si el id de ejecución, el número de paso o la zona horaria no son válidos.
        """
        if not _RUN_ID_FORMAT.fullmatch(self.run_id):
            raise ValueError("run_id debe tener 8 caracteres hexadecimales en minúsculas")
        if self.step_number is not None and not 0 <= self.step_number <= _MAX_STEP_NUMBER:
            raise ValueError("step_number debe estar entre 0 y 99")
        if self.timestamp.tzinfo is None:
            raise ValueError("timestamp debe incluir la zona horaria")
        object.__setattr__(self, "identification", mask_identification(self.identification))

    @property
    def step_label(self) -> str | None:
        """Paso con su número (``p03 login``); ``None`` si el evento no pertenece a un paso."""
        if self.step_number is None or self.step_name is None:
            return None
        return f"p{self.step_number:02d} {self.step_name}"
