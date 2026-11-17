"""Puerto ListingFetcher: obtiene del portal el listado de comprobantes recibidos de un tipo.

El tipo llega como parámetro (``VoucherType``): el mismo flujo sirve para facturas que para
cualquier otro tipo registrado (ADR-007). Un tipo no habilitado se rechaza antes de abrir el portal.
"""

from typing import Protocol

from sri_descargas.domain.enums.voucher_type_enum import VoucherType


class ListingFetcher(Protocol):
    """Descarga el listado ``.txt`` de comprobantes recibidos por tipo, año, mes y día."""

    def ensure_enabled(self, voucher_type: VoucherType) -> None:
        """Comprueba que el tipo esté habilitado, sin abrir el portal.

        Raises:
            VoucherTypeNotEnabledError: Si el tipo no está habilitado.
        """
        ...

    def fetch(self, voucher_type: VoucherType, year: int, month: int, day: int | None) -> bytes:
        """Obtiene el listado tal como lo entrega el portal.

        Args:
            voucher_type: Tipo de comprobante a listar.
            year: Año de emisión.
            month: Mes de emisión, de 1 a 12.
            day: Día de emisión, o ``None`` para todo el mes.

        Returns:
            Los bytes del archivo del portal, sin modificar; vacío si no hay comprobantes.

        Raises:
            VoucherTypeNotEnabledError: Si el tipo no está habilitado.
            JobFailedError: Si el portal falla (captcha vencido, portal no disponible...).
        """
        ...
