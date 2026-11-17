"""Pruebas unitarias de la solicitud de descarga: tipos, modo, clave y razones de rechazo."""

from datetime import date

import pytest

from sri_descargas.domain.download_request import DownloadRequest
from sri_descargas.domain.enums.download_mode_enum import DownloadMode
from sri_descargas.domain.enums.voucher_type_enum import VoucherType
from sri_descargas.domain.job_errors import InvalidDownloadRequestError

TODAY = date(2026, 11, 16)
PASSWORD = "Cl4ve-F1ctic1a"  # pragma: allowlist secret


def build(**overrides: object) -> DownloadRequest:
    values: dict[str, object] = {
        "identification": "1710034065",
        "password": PASSWORD,
        "date_from": "2026-03-01",
        "date_to": "2026-03-31",
        "voucher_types": ["01"],
        "download_mode": None,
        "today": TODAY,
    }
    values.update(overrides)
    return DownloadRequest.create(**values)  # type: ignore[arg-type]


def reasons(**overrides: object) -> tuple[str, ...]:
    with pytest.raises(InvalidDownloadRequestError) as error:
        build(**overrides)
    return error.value.reasons


@pytest.mark.tc("US-002/TC-001")
def test_una_solicitud_valida_conserva_sus_datos() -> None:
    request = build()

    assert request.identification == "1710034065"
    assert request.password == PASSWORD
    assert request.voucher_types == (VoucherType.INVOICE,)
    assert request.download_mode is DownloadMode.PENDING
    assert request.period.effective_date_to == date(2026, 3, 31)


@pytest.mark.tc("US-002/TC-018")
def test_acepta_uno_o_varios_tipos_distintos_y_los_conserva_en_orden() -> None:
    request = build(voucher_types=["01", "04", "07"])

    assert request.voucher_types == (
        VoucherType.INVOICE,
        VoucherType.CREDIT_NOTE,
        VoucherType.WITHHOLDING,
    )


@pytest.mark.tc("US-002/TC-021")
def test_acepta_los_seis_codigos_del_catalogo() -> None:
    codes = ["01", "03", "04", "05", "06", "07"]

    assert [t.value for t in build(voucher_types=codes).voucher_types] == codes


@pytest.mark.tc("US-002/TC-019")
@pytest.mark.parametrize("types", [None, []])
def test_los_tipos_son_obligatorios_y_no_hay_valor_por_defecto(types: object) -> None:
    found = reasons(voucher_types=types)

    assert any("tipo de comprobante" in reason for reason in found)


@pytest.mark.tc("US-002/TC-020")
def test_un_tipo_repetido_se_rechaza() -> None:
    assert any("repet" in reason for reason in reasons(voucher_types=["01", "01"]))


@pytest.mark.tc("US-002/TC-009")
@pytest.mark.parametrize("code", ["99", "1", "001", "AB", ""])
def test_un_tipo_desconocido_se_rechaza(code: str) -> None:
    assert any("desconocido" in reason for reason in reasons(voucher_types=["01", code]))


@pytest.mark.tc("US-002/TC-057", "US-002/TC-061")
def test_el_modo_ausente_es_pending() -> None:
    assert build(download_mode=None).download_mode is DownloadMode.PENDING


@pytest.mark.tc("US-002/TC-058")
@pytest.mark.parametrize("mode", list(DownloadMode))
def test_los_tres_modos_validos_se_aceptan(mode: DownloadMode) -> None:
    assert build(download_mode=mode.value).download_mode is mode


@pytest.mark.tc("US-002/TC-059", "US-002/TC-060")
@pytest.mark.parametrize("mode", ["NONE", "RETRY", "", "pending", "Pending", " ALL"])
def test_un_modo_no_reconocido_se_rechaza_y_distingue_mayusculas(mode: str) -> None:
    assert any("modo de descarga" in reason for reason in reasons(download_mode=mode))


@pytest.mark.tc("US-002/TC-003")
def test_una_identificacion_invalida_se_rechaza() -> None:
    assert any("identificación" in reason for reason in reasons(identification="1710034066"))


def test_la_clave_vacia_se_rechaza_sin_repetirla() -> None:
    found = reasons(password="")

    assert any("clave" in reason for reason in found)


@pytest.mark.tc("US-002/TC-013")
def test_se_reunen_todas_las_razones_de_rechazo_a_la_vez() -> None:
    found = reasons(
        identification="123",
        date_from="2026-13-01",
        voucher_types=[],
        download_mode="NONE",
    )

    assert len(found) == 4


def test_las_razones_no_incluyen_la_clave_ni_la_identificacion() -> None:
    found = reasons(identification="1710034066", password=PASSWORD, voucher_types=["99"])

    assert all(PASSWORD not in reason and "1710034066" not in reason for reason in found)


def test_la_clave_no_aparece_en_la_representacion_de_la_solicitud() -> None:
    assert PASSWORD not in repr(build())
