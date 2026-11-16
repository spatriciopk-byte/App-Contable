"""Guardián de URLs salientes: permite solo las URLs cuyo dominio figura en la lista blanca."""

from urllib.parse import urlsplit

from sri_descargas.domain.allowlist import DOMAINS_LOCATION, Allowlist


class OutboundUrlBlockedError(PermissionError):
    """Se bloqueó una conexión saliente; el mensaje nombra solo el dominio, en español.

    Attributes:
        domain: Dominio bloqueado, sin credenciales, puerto ni parámetros de la URL.
    """

    def __init__(self, domain: str) -> None:
        """Crea el error con el dominio bloqueado."""
        super().__init__(
            f"Conexión bloqueada: el dominio {domain} no figura en {DOMAINS_LOCATION}."
        )
        self.domain = domain


class OutboundUrlGuard:
    """Comprueba cada URL saliente contra ``allowed_domains`` antes de conectarse.

    Args:
        allowlist: Lista blanca vigente.
    """

    _NO_DOMAIN = "(sin dominio)"

    def __init__(self, allowlist: Allowlist) -> None:
        """Guarda la lista blanca con la que se comprueban las URLs."""
        self._allowlist = allowlist

    def check(self, url: str) -> None:
        """Lanza ``OutboundUrlBlockedError`` si el dominio de la URL no está permitido.

        Args:
            url: URL a la que se quiere conectar.

        Raises:
            OutboundUrlBlockedError: Si la URL no tiene dominio o este no figura en la lista.
        """
        domain = urlsplit(url).hostname
        if domain is None:
            raise OutboundUrlBlockedError(self._NO_DOMAIN)
        if not self._allowlist.is_domain_allowed(domain):
            raise OutboundUrlBlockedError(domain)
