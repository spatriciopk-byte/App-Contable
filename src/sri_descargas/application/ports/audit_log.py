"""Puerto AuditLog: registro de la bitácora que usan los casos de uso y los adaptadores."""

from typing import Protocol

from sri_descargas.domain.audit_event import AuditEvent
from sri_descargas.domain.enums.audit_status_enum import AuditStatus
from sri_descargas.domain.enums.run_result_enum import RunResult


class AuditLog(Protocol):
    """Bitácora de ejecución; quien la usa no conoce el archivo ni el formato."""

    def start_run(self, identification: str) -> str:
        """Abre una ejecución, escribe su evento de inicio y devuelve su id de 8 hexadecimales."""
        ...

    def record(
        self,
        run_id: str,
        step_number: int,
        step_name: str,
        status: AuditStatus,
        detail: str,
    ) -> AuditEvent:
        """Registra un evento de un paso de la ejecución y devuelve el evento escrito."""
        ...

    def finish_run(self, run_id: str, result: RunResult, last_step: str | None) -> AuditEvent:
        """Cierra la ejecución con su resultado y el último paso alcanzado (``pNN nombre``)."""
        ...
