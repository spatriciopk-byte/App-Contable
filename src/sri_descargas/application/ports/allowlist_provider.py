"""Puerto AllowlistProvider: contrato para obtener la lista blanca de orígenes, hosts y dominios.

La implementación inicial lee un archivo TOML; el dominio y la aplicación solo conocen este
protocolo, así que la fuente puede cambiar sin tocarlos (ADR-007 y ADR-011).
"""

from typing import Protocol

from sri_descargas.domain.allowlist import Allowlist


class AllowlistProvider(Protocol):
    """Entrega la lista blanca vigente."""

    def load(self) -> Allowlist:
        """Lee y valida la lista blanca.

        Returns:
            La lista blanca validada.

        Raises:
            AllowlistError: Si la fuente no existe o su contenido es inválido.
        """
        ...
