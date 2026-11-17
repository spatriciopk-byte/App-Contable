"""Errores del dominio de los tipos de comprobante: solicitar un tipo que no está habilitado."""

from sri_descargas.domain.enums.voucher_type_enum import VoucherType


class VoucherTypeNotEnabledError(ValueError):
    """Se pidió un tipo de comprobante que el motor todavía no obtiene del portal.

    Attributes:
        voucher_type: Tipo solicitado que no está habilitado.
    """

    def __init__(self, voucher_type: VoucherType) -> None:
        """Crea el error con un mensaje en español que nombra el código del tipo."""
        super().__init__(
            f"El tipo de comprobante {voucher_type.value} no está habilitado para la descarga."
        )
        self.voucher_type = voucher_type
