"""Credenciales del cliente en el portal: la clave vive solo en memoria y nunca se serializa.

El texto del objeto muestra la identificación parcialmente oculta y omite la clave; copiarlo o
serializarlo está prohibido para que la clave no salga de la memoria del trabajo.
"""

from dataclasses import dataclass
from typing import NoReturn

from sri_descargas.domain.identification import mask_identification


@dataclass(frozen=True, repr=False)
class PortalCredentials:
    """Identificación y clave del SRI con las que se inicia sesión en el portal.

    Attributes:
        identification: Cédula o RUC del cliente.
        password: Clave del SRI; solo en memoria, nunca en texto, logs ni archivos.
    """

    identification: str
    password: str

    def __repr__(self) -> str:
        """Muestra la identificación parcialmente oculta y nunca la clave."""
        return f"PortalCredentials(identification={mask_identification(self.identification)!r})"

    __str__ = __repr__

    def __reduce__(self) -> NoReturn:
        """Impide copiar o serializar las credenciales (pickle, copy)."""
        raise TypeError("Las credenciales del portal no se pueden copiar ni serializar.")
