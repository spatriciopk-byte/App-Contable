"""Tipos de comprobante electrónico que el motor puede descargar (sección 1.3 del SRS-001)."""

from enum import StrEnum


class VoucherType(StrEnum):
    """Código de tipo de comprobante del SRI; el valor es el código de dos dígitos."""

    INVOICE = "01"
    PURCHASE_SETTLEMENT = "03"
    CREDIT_NOTE = "04"
    DEBIT_NOTE = "05"
    WAYBILL = "06"
    WITHHOLDING = "07"
