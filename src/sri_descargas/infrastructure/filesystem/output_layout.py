"""Estructura de carpetas de salida por cliente y mes de emisión (ADR-008).

``<destino>/<identificación>/<AAAA-MM>/`` con las subcarpetas ``listados``, ``xml`` y ``pdf`` y el
Excel del mes. Las subcarpetas se declaran en una tabla: agregar una no exige cambiar los métodos.
"""

import re
from pathlib import Path

# Subcarpetas de cada mes de emisión; agregar una entrada la crea junto con las demás
MONTH_SUBDIRECTORIES = ("listados", "xml", "pdf")
_MONTH_FORMAT = re.compile(r"[0-9]{4}-[0-9]{2}")
_IDENTIFICATION_FORMAT = re.compile(r"[0-9]+")


def _check_identification(identification: str) -> str:
    """Rechaza una identificación que no sea solo dígitos para no salir de la carpeta de destino."""
    if not _IDENTIFICATION_FORMAT.fullmatch(identification):
        raise ValueError("La identificación debe contener solo dígitos para formar la carpeta.")
    return identification


def _check_month(month: str) -> str:
    """Rechaza un mes que no tenga el formato ``AAAA-MM``."""
    if not _MONTH_FORMAT.fullmatch(month):
        raise ValueError("El mes de emisión debe tener el formato AAAA-MM.")
    return month


class OutputLayout:
    """Resuelve las rutas de los archivos de un cliente bajo la carpeta de destino."""

    def __init__(self, root: Path) -> None:
        """Crea la estructura sobre la carpeta de destino configurada al arrancar."""
        self._root = root

    def month_directory(self, identification: str, month: str) -> Path:
        """Devuelve ``<destino>/<identificación>/<AAAA-MM>``."""
        return self._root / _check_identification(identification) / _check_month(month)

    def create_month_directories(self, identification: str, month: str) -> Path:
        """Crea la carpeta del mes con sus subcarpetas y devuelve la carpeta del mes."""
        directory = self.month_directory(identification, month)
        for name in MONTH_SUBDIRECTORIES:
            (directory / name).mkdir(parents=True, exist_ok=True)
        return directory

    def xml_file(self, identification: str, month: str, access_key: str) -> Path:
        """Devuelve la ruta del XML autorizado de una clave de acceso."""
        return self.month_directory(identification, month) / "xml" / f"{access_key}.xml"

    def pdf_file(self, identification: str, month: str, access_key: str) -> Path:
        """Devuelve la ruta del RIDE (PDF) de una clave de acceso."""
        return self.month_directory(identification, month) / "pdf" / f"{access_key}.pdf"

    def excel_file(self, identification: str, month: str) -> Path:
        """Devuelve la ruta del Excel del mes de un cliente."""
        name = f"comprobantes_{identification}_{month}.xlsx"
        return self.month_directory(identification, month) / name
