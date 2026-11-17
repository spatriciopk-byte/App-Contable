"""Almacén de listados en disco: ``<destino>/<identificación>/<AAAA-MM>/listados/`` (ADR-008)."""

from pathlib import Path

from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.infrastructure.filesystem.output_layout import OutputLayout


class ListingFileStore:
    """Implementa ``ListingStore`` guardando el listado original en la carpeta del mes."""

    def __init__(self, layout: OutputLayout) -> None:
        """Recibe la estructura de carpetas de salida."""
        self._layout = layout

    def save(
        self, identification: str, month: str, voucher_type: VoucherType, content: bytes
    ) -> Path:
        """Guarda el listado byte a byte, reemplazando el anterior del mismo tipo y mes."""
        directory = self._layout.create_month_directories(identification, month)
        path = directory / "listados" / f"listado_{voucher_type.value}_{month}.txt"
        path.write_bytes(content)
        return path
