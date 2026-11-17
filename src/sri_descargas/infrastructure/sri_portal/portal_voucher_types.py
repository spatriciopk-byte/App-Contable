"""Registro de tipos del portal: código del selector del portal ↔ tipo de comprobante del SRI.

Habilitar un tipo es registrarlo: no hay ramas por tipo en el flujo. La guía de remisión no se
ofrece en el portal y por eso no figura en el registro.
"""

from collections.abc import Iterable
from dataclasses import dataclass

from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.voucher_type_errors import VoucherTypeNotEnabledError


@dataclass(frozen=True)
class PortalVoucherType:
    """Un tipo de comprobante tal como lo ofrece el selector del portal.

    Attributes:
        voucher_type: Tipo del SRI (``01``, ``03``, ``04``, ``05``, ``07``).
        portal_code: Valor propio del portal en el selector de tipo (``1``, ``2``, ``3``...).
        name: Nombre legible del tipo.
    """

    voucher_type: VoucherType
    portal_code: str
    name: str


# Tipos que ofrece el portal (LAB-002): su código del selector no coincide con el del SRI
PORTAL_VOUCHER_TYPES = (
    PortalVoucherType(VoucherType.INVOICE, "1", "factura"),
    PortalVoucherType(VoucherType.PURCHASE_SETTLEMENT, "2", "liquidación de compra"),
    PortalVoucherType(VoucherType.CREDIT_NOTE, "3", "nota de crédito"),
    PortalVoucherType(VoucherType.DEBIT_NOTE, "4", "nota de débito"),
    PortalVoucherType(VoucherType.WITHHOLDING, "6", "retención"),
)
_DEFAULT_ENABLED = frozenset({VoucherType.INVOICE})


class PortalVoucherTypeRegistry:
    """Traduce tipos del SRI a códigos del portal y decide cuáles están habilitados."""

    def __init__(self, types: Iterable[PortalVoucherType], enabled: Iterable[VoucherType]) -> None:
        """Registra los tipos que ofrece el portal y cuáles de ellos se pueden descargar.

        Args:
            types: Tipos que ofrece el selector del portal.
            enabled: Tipos habilitados; cada uno debe estar entre los que ofrece el portal.

        Raises:
            ValueError: Si se habilita un tipo que el portal no ofrece.
        """
        self._by_type = {entry.voucher_type: entry for entry in types}
        self._by_portal_code = {entry.portal_code: entry for entry in self._by_type.values()}
        enabled_types = set(enabled)
        missing = enabled_types - self._by_type.keys()
        if missing:
            codes = ", ".join(sorted(voucher_type.value for voucher_type in missing))
            raise ValueError(f"El portal no ofrece los tipos que se quieren habilitar: {codes}.")
        self._enabled = frozenset(enabled_types)

    @property
    def enabled(self) -> tuple[VoucherType, ...]:
        """Tipos habilitados, en el orden del registro."""
        return tuple(t for t in self._by_type if t in self._enabled)

    def ensure_enabled(self, voucher_type: VoucherType) -> None:
        """Comprueba que el tipo esté habilitado.

        Raises:
            VoucherTypeNotEnabledError: Si el tipo no está habilitado.
        """
        if voucher_type not in self._enabled:
            raise VoucherTypeNotEnabledError(voucher_type)

    def portal_code_for(self, voucher_type: VoucherType) -> str:
        """Devuelve el valor del selector del portal para un tipo habilitado.

        Raises:
            VoucherTypeNotEnabledError: Si el tipo no está habilitado.
        """
        self.ensure_enabled(voucher_type)
        return self._by_type[voucher_type].portal_code

    def voucher_type_for(self, portal_code: str) -> VoucherType:
        """Devuelve el tipo del SRI que corresponde a un código del selector del portal.

        Raises:
            KeyError: Si el portal no ofrece ese código.
        """
        return self._by_portal_code[portal_code].voucher_type


def default_registry() -> PortalVoucherTypeRegistry:
    """Registro con los tipos del portal y solo la factura habilitada."""
    return PortalVoucherTypeRegistry(PORTAL_VOUCHER_TYPES, enabled=_DEFAULT_ENABLED)
