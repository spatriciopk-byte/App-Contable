"""Pruebas unitarias del almacén de listados: carpeta ``listados`` del mes de cada cliente."""

from pathlib import Path

import pytest

from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.infrastructure.filesystem.listing_file_store import ListingFileStore
from sri_descargas.infrastructure.filesystem.output_layout import OutputLayout


def test_the_listing_is_saved_byte_for_byte_in_the_listados_folder_of_the_month(
    tmp_path: Path,
) -> None:
    store = ListingFileStore(OutputLayout(tmp_path))
    content = "ÓPTICA\tNIÑO\r\n".encode("latin-1")

    path = store.save("1790012345001", "2026-10", VoucherType.INVOICE, content)

    assert path == tmp_path / "1790012345001" / "2026-10" / "listados" / "listado_01_2026-10.txt"
    assert path.read_bytes() == content


def test_each_type_has_its_own_file_in_the_same_month(tmp_path: Path) -> None:
    store = ListingFileStore(OutputLayout(tmp_path))

    invoices = store.save("1790012345001", "2026-10", VoucherType.INVOICE, b"a")
    credit_notes = store.save("1790012345001", "2026-10", VoucherType.CREDIT_NOTE, b"b")

    assert invoices != credit_notes
    assert invoices.read_bytes() == b"a"
    assert credit_notes.read_bytes() == b"b"


def test_saving_again_replaces_the_previous_listing(tmp_path: Path) -> None:
    store = ListingFileStore(OutputLayout(tmp_path))

    store.save("1790012345001", "2026-10", VoucherType.INVOICE, b"viejo")
    path = store.save("1790012345001", "2026-10", VoucherType.INVOICE, b"nuevo")

    assert path.read_bytes() == b"nuevo"


def test_an_identification_that_could_leave_the_folder_is_rejected(tmp_path: Path) -> None:
    store = ListingFileStore(OutputLayout(tmp_path))

    with pytest.raises(ValueError, match="dígitos"):
        store.save("../fuera", "2026-10", VoucherType.INVOICE, b"x")
