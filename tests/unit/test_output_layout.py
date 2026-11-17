"""Pruebas unitarias de la estructura de carpetas de salida por cliente y mes (ADR-008)."""

from pathlib import Path

import pytest

from sri_descargas.infrastructure.filesystem.output_layout import OutputLayout

IDENTIFICATION = "1710034065"


@pytest.mark.tc("US-002/TC-054")
def test_la_carpeta_del_mes_es_destino_identificacion_y_mes(tmp_path: Path) -> None:
    layout = OutputLayout(tmp_path)

    assert (
        layout.month_directory(IDENTIFICATION, "2026-03") == tmp_path / IDENTIFICATION / "2026-03"
    )


@pytest.mark.tc("US-002/TC-055")
def test_cada_mes_de_emision_tiene_su_propia_carpeta(tmp_path: Path) -> None:
    layout = OutputLayout(tmp_path)

    january = layout.month_directory(IDENTIFICATION, "2026-01")
    february = layout.month_directory(IDENTIFICATION, "2026-02")

    assert january != february
    assert (january.name, february.name) == ("2026-01", "2026-02")


def test_las_subcarpetas_son_listados_xml_y_pdf(tmp_path: Path) -> None:
    layout = OutputLayout(tmp_path)

    created = layout.create_month_directories(IDENTIFICATION, "2026-03")

    month = tmp_path / IDENTIFICATION / "2026-03"
    assert created == month
    assert sorted(p.name for p in month.iterdir()) == ["listados", "pdf", "xml"]


def test_los_archivos_de_un_comprobante_usan_la_clave_de_acceso(tmp_path: Path) -> None:
    layout = OutputLayout(tmp_path)
    key = "0103202601179001234500110010010000012341234567811"

    assert layout.xml_file(IDENTIFICATION, "2026-03", key) == (
        tmp_path / IDENTIFICATION / "2026-03" / "xml" / f"{key}.xml"
    )
    assert layout.pdf_file(IDENTIFICATION, "2026-03", key) == (
        tmp_path / IDENTIFICATION / "2026-03" / "pdf" / f"{key}.pdf"
    )


def test_el_excel_del_mes_incluye_la_identificacion_y_el_mes(tmp_path: Path) -> None:
    layout = OutputLayout(tmp_path)

    assert layout.excel_file(IDENTIFICATION, "2026-03") == (
        tmp_path / IDENTIFICATION / "2026-03" / "comprobantes_1710034065_2026-03.xlsx"
    )


def test_crear_las_carpetas_dos_veces_no_falla(tmp_path: Path) -> None:
    layout = OutputLayout(tmp_path)

    layout.create_month_directories(IDENTIFICATION, "2026-03")
    layout.create_month_directories(IDENTIFICATION, "2026-03")

    assert (tmp_path / IDENTIFICATION / "2026-03" / "xml").is_dir()


@pytest.mark.parametrize("identification", ["", "../otro", "17/10", "17\\10", "..\\x"])
def test_una_identificacion_con_separadores_no_sale_de_la_carpeta_de_destino(
    tmp_path: Path, identification: str
) -> None:
    layout = OutputLayout(tmp_path)

    with pytest.raises(ValueError, match="identificación"):
        layout.month_directory(identification, "2026-03")


@pytest.mark.parametrize("month", ["2026-3", "26-03", "2026/03", "../2026", ""])
def test_un_mes_con_formato_invalido_se_rechaza(tmp_path: Path, month: str) -> None:
    layout = OutputLayout(tmp_path)

    with pytest.raises(ValueError, match="mes"):
        layout.month_directory(IDENTIFICATION, month)
