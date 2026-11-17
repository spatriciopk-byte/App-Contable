"""Puerto ListingStore: conserva cada listado del portal tal como llegó, sin conocer el disco."""

from pathlib import Path
from typing import Protocol

from sri_descargas.domain.enums.voucher_type_enum import VoucherType


class ListingStore(Protocol):
    """Guarda el listado original de un cliente, un mes y un tipo de comprobante."""

    def save(
        self, identification: str, month: str, voucher_type: VoucherType, content: bytes
    ) -> Path:
        """Guarda el listado sin modificarlo y devuelve dónde quedó.

        Args:
            identification: Identificación del cliente.
            month: Mes del listado, ``AAAA-MM``.
            voucher_type: Tipo de comprobante del listado.
            content: Bytes del listado tal como llegó del portal.

        Returns:
            La ruta del archivo guardado.
        """
        ...
