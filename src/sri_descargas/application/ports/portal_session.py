"""Puerto PortalSession: sesión autenticada del portal que usa cualquier consulta del portal.

El listado de cualquier tipo de comprobante pide una sesión sin saber cómo se inicia ni qué
automatiza el portal (ADR-007); la página que entrega la define el adaptador.
"""

from contextlib import AbstractContextManager
from typing import Protocol

from sri_descargas.application.ports.job_runner import ProgressReporter
from sri_descargas.domain.portal_credentials import PortalCredentials


class PortalSession[PageT](Protocol):
    """Abre una sesión del cliente en el portal y la cierra al salir del contexto."""

    def open(
        self, credentials: PortalCredentials, reporter: ProgressReporter
    ) -> AbstractContextManager[PageT]:
        """Inicia sesión, o reutiliza la guardada, y entrega la página autenticada.

        El navegador y la sesión se liberan al salir del contexto, termine bien, falle o se
        cancele el trabajo. El ``reporter`` avisa ``awaiting_captcha`` y ``captcha_resolved``.

        Args:
            credentials: Identificación y clave del cliente, solo en memoria.
            reporter: Canal para informar el captcha al trabajo.

        Returns:
            Un contexto cuyo valor es la página autenticada.

        Raises:
            JobFailedError: ``SRI_CREDENTIALS_REJECTED`` si el portal rechaza la identificación o
                la clave (un solo intento, sin reintento), o ``CAPTCHA_TIMEOUT`` si nadie resuelve
                el captcha a tiempo.
        """
        ...
