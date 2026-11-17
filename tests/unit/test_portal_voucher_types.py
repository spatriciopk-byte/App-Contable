"""Pruebas unitarias del registro de tipos del portal: mapeo, tipos habilitados y rechazo."""

import pytest

from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.voucher_type_errors import VoucherTypeNotEnabledError
from sri_descargas.infrastructure.sri_portal.portal_voucher_types import (
    PORTAL_VOUCHER_TYPES,
    PortalVoucherType,
    PortalVoucherTypeRegistry,
    default_registry,
)


@pytest.mark.parametrize(
    ("portal_code", "voucher_type"),
    [
        ("1", VoucherType.INVOICE),
        ("2", VoucherType.PURCHASE_SETTLEMENT),
        ("3", VoucherType.CREDIT_NOTE),
        ("4", VoucherType.DEBIT_NOTE),
        ("6", VoucherType.WITHHOLDING),
    ],
)
def test_the_portal_code_maps_to_the_sri_voucher_type(
    portal_code: str, voucher_type: VoucherType
) -> None:
    registry = PortalVoucherTypeRegistry(
        PORTAL_VOUCHER_TYPES,
        enabled={entry.voucher_type for entry in PORTAL_VOUCHER_TYPES},
    )

    assert registry.voucher_type_for(portal_code) is voucher_type
    assert registry.portal_code_for(voucher_type) == portal_code


def test_the_waybill_is_not_offered_by_the_portal() -> None:
    codes = {entry.voucher_type for entry in PORTAL_VOUCHER_TYPES}

    assert VoucherType.WAYBILL not in codes


def test_only_the_invoice_is_enabled_by_default() -> None:
    registry = default_registry()

    assert registry.enabled == (VoucherType.INVOICE,)
    assert registry.portal_code_for(VoucherType.INVOICE) == "1"


@pytest.mark.parametrize(
    "voucher_type",
    [
        VoucherType.PURCHASE_SETTLEMENT,
        VoucherType.CREDIT_NOTE,
        VoucherType.DEBIT_NOTE,
        VoucherType.WITHHOLDING,
        VoucherType.WAYBILL,
    ],
)
def test_a_type_that_is_not_enabled_is_rejected_with_a_spanish_message(
    voucher_type: VoucherType,
) -> None:
    registry = default_registry()

    with pytest.raises(VoucherTypeNotEnabledError) as error:
        registry.ensure_enabled(voucher_type)

    assert error.value.voucher_type is voucher_type
    assert voucher_type.value in str(error.value)
    assert "no está habilitado" in str(error.value)


def test_portal_code_for_a_disabled_type_is_rejected_too() -> None:
    with pytest.raises(VoucherTypeNotEnabledError):
        default_registry().portal_code_for(VoucherType.CREDIT_NOTE)


def test_enabling_another_type_only_requires_registering_it() -> None:
    registry = PortalVoucherTypeRegistry(
        PORTAL_VOUCHER_TYPES, enabled={VoucherType.INVOICE, VoucherType.CREDIT_NOTE}
    )

    registry.ensure_enabled(VoucherType.CREDIT_NOTE)
    assert registry.portal_code_for(VoucherType.CREDIT_NOTE) == "3"
    assert registry.enabled == (VoucherType.INVOICE, VoucherType.CREDIT_NOTE)


def test_a_custom_registry_can_add_a_type_without_touching_the_flow() -> None:
    extra = PortalVoucherType(VoucherType.WAYBILL, "9", "guía de remisión")
    registry = PortalVoucherTypeRegistry([extra], enabled={VoucherType.WAYBILL})

    assert registry.portal_code_for(VoucherType.WAYBILL) == "9"


def test_an_unknown_portal_code_is_rejected() -> None:
    with pytest.raises(KeyError):
        default_registry().voucher_type_for("99")


def test_enabling_a_type_that_the_portal_does_not_offer_is_an_error() -> None:
    with pytest.raises(ValueError, match="06"):
        PortalVoucherTypeRegistry(PORTAL_VOUCHER_TYPES, enabled={VoucherType.WAYBILL})
