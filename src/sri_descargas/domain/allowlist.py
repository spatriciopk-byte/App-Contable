"""Lista blanca de orígenes CORS, hosts entrantes y dominios salientes, con su validación.

Es una regla de dominio pura: no sabe de dónde se lee (TOML u otra fuente). Todo lo que no figura en
una lista se bloquea; una lista de orígenes vacía no permite ninguno y el comodín ``*`` no se acepta
en ninguna de las tres listas (ADR-011).
"""

from dataclasses import dataclass

ORIGINS_LOCATION = "[cors] allowed_origins"
HOSTS_LOCATION = "[inbound] allowed_hosts"
DOMAINS_LOCATION = "[outbound] allowed_domains"
_WILDCARD = "*"
_IPV6_BRACKET = "["


class AllowlistError(ValueError):
    """La lista blanca es inválida; el mensaje está en español y nombra la sección y la clave."""


def _clean(location: str, entries: tuple[str, ...], lowercase: bool) -> tuple[str, ...]:
    """Valida cada entrada y devuelve las entradas sin espacios sobrantes.

    Args:
        location: Sección y clave de la lista, para nombrarlas en el error.
        entries: Entradas de la lista.
        lowercase: Si es ``True``, las entradas se normalizan a minúsculas (hosts y dominios).

    Raises:
        AllowlistError: Si una entrada está vacía o es el comodín ``*``.
    """
    cleaned: list[str] = []
    for entry in entries:
        value = entry.strip()
        if not value:
            raise AllowlistError(f"{location}: no se admiten entradas vacías.")
        if value == _WILDCARD:
            raise AllowlistError(f"{location}: no se admite el comodín {_WILDCARD}.")
        cleaned.append(value.lower() if lowercase else value)
    return tuple(cleaned)


def host_without_port(host: str) -> str:
    """Quita el puerto de un valor de cabecera ``Host`` o de un host de escucha.

    Args:
        host: Valor como ``nombre:puerto``, ``[::1]:puerto``, un nombre sin puerto o ``::1``.

    Returns:
        El nombre del host en minúsculas y sin corchetes ni puerto.
    """
    value = host.strip().lower()
    if value.startswith(_IPV6_BRACKET):
        return value[1:].split("]", 1)[0]
    if value.count(":") == 1:
        return value.split(":", 1)[0]
    return value


@dataclass(frozen=True)
class Allowlist:
    """Política de acceso del motor.

    Attributes:
        allowed_origins: Orígenes web que pueden llamar a la API (coincidencia exacta).
        allowed_hosts: Valores permitidos de la cabecera ``Host`` y del host de escucha.
        allowed_domains: Dominios a los que el motor puede conectarse (coincidencia exacta).
    """

    allowed_origins: tuple[str, ...] = ()
    allowed_hosts: tuple[str, ...] = ()
    allowed_domains: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Valida y normaliza las tres listas.

        Raises:
            AllowlistError: Si alguna lista tiene entradas vacías o el comodín ``*``.
        """
        object.__setattr__(
            self, "allowed_origins", _clean(ORIGINS_LOCATION, self.allowed_origins, False)
        )
        object.__setattr__(self, "allowed_hosts", _clean(HOSTS_LOCATION, self.allowed_hosts, True))
        object.__setattr__(
            self, "allowed_domains", _clean(DOMAINS_LOCATION, self.allowed_domains, True)
        )

    def is_origin_allowed(self, origin: str) -> bool:
        """Indica si un origen web figura en la lista (esquema, host y puerto exactos)."""
        return origin in self.allowed_origins

    def is_host_allowed(self, host: str) -> bool:
        """Indica si un host, con o sin puerto, figura en la lista de hosts."""
        return host_without_port(host) in self.allowed_hosts

    def is_domain_allowed(self, domain: str) -> bool:
        """Indica si un dominio figura exactamente en la lista de dominios salientes."""
        return domain.strip().lower() in self.allowed_domains
