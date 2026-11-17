"""Pruebas unitarias del período: formato, orden, mes futuro, 12 meses y recorte a hoy."""

from datetime import date

import pytest

from sri_descargas.domain.download_period import resolve_period
from sri_descargas.domain.job_errors import InvalidDownloadRequestError

TODAY = date(2026, 11, 16)


def invalid_reason(date_from: str, date_to: str) -> str:
    with pytest.raises(InvalidDownloadRequestError) as error:
        resolve_period(date_from, date_to, TODAY)
    assert len(error.value.reasons) == 1
    return error.value.reasons[0]


@pytest.mark.tc("US-002/TC-001")
def test_un_periodo_valido_conserva_las_fechas_solicitadas() -> None:
    period = resolve_period("2026-03-01", "2026-03-31", TODAY)

    assert (period.date_from, period.date_to) == (date(2026, 3, 1), date(2026, 3, 31))
    assert (period.effective_date_from, period.effective_date_to) == (
        date(2026, 3, 1),
        date(2026, 3, 31),
    )


@pytest.mark.tc("US-002/TC-002")
def test_un_solo_dia_es_un_periodo_valido() -> None:
    period = resolve_period("2026-03-10", "2026-03-10", TODAY)

    assert period.effective_date_from == period.effective_date_to == date(2026, 3, 10)


@pytest.mark.tc("US-002/TC-005")
@pytest.mark.parametrize(
    "text",
    ["2026/03/01", "01-03-2026", "2026-3-1", "20260301", "2026-02-30", "2026-13-01", "", "abc"],
)
def test_formato_invalido_o_fecha_inexistente(text: str) -> None:
    assert "AAAA-MM-DD" in invalid_reason(text, "2026-03-31")
    assert "AAAA-MM-DD" in invalid_reason("2026-03-01", text)


def test_el_anio_bisiesto_define_si_el_29_de_febrero_existe() -> None:
    assert resolve_period("2028-02-29", "2028-02-29", date(2028, 3, 1)).date_from == date(
        2028, 2, 29
    )
    assert "AAAA-MM-DD" in invalid_reason("2026-02-29", "2026-03-01")


@pytest.mark.tc("US-002/TC-006")
def test_date_from_posterior_a_date_to() -> None:
    assert "posterior" in invalid_reason("2026-02-01", "2026-01-31")


@pytest.mark.tc("US-002/TC-007")
def test_date_from_posterior_a_hoy() -> None:
    assert "hoy" in invalid_reason("2026-11-17", "2026-11-30")


@pytest.mark.tc("US-002/TC-008")
def test_un_rango_de_13_meses_calendario_se_rechaza() -> None:
    assert "12 meses" in invalid_reason("2025-11-15", "2026-11-14")


@pytest.mark.tc("US-002/TC-010")
def test_un_rango_de_12_meses_calendario_termina_hoy_y_se_acepta() -> None:
    period = resolve_period("2025-12-01", "2026-11-16", TODAY)

    assert period.effective_date_to == date(2026, 11, 16)


@pytest.mark.tc("US-002/TC-010")
def test_doce_meses_calendario_inclusive_aunque_el_rango_dure_menos_de_un_anio() -> None:
    # De diciembre 2025 a noviembre 2026 hay 12 meses; el 2025-12-31 al 2026-11-01 también
    assert resolve_period("2025-12-31", "2026-11-01", TODAY).date_from == date(2025, 12, 31)


@pytest.mark.tc("US-002/TC-050")
def test_date_to_en_el_mes_actual_se_recorta_a_hoy() -> None:
    period = resolve_period("2026-01-01", "2026-11-30", TODAY)

    assert period.date_to == date(2026, 11, 30)
    assert period.effective_date_to == TODAY
    assert period.effective_date_from == date(2026, 1, 1)


@pytest.mark.tc("US-002/TC-051")
def test_date_to_igual_a_hoy_no_se_recorta() -> None:
    period = resolve_period("2026-11-01", "2026-11-16", TODAY)

    assert period.effective_date_to == period.date_to == TODAY


@pytest.mark.tc("US-002/TC-052")
def test_un_mes_futuro_se_rechaza_sin_recortar() -> None:
    assert "futuro" in invalid_reason("2026-10-01", "2026-12-31")


def test_las_reglas_se_evaluan_en_orden_y_la_primera_que_falla_responde() -> None:
    # También hay mes futuro y más de 12 meses, pero el orden de fechas es la primera regla
    assert "posterior a la fecha final" in invalid_reason("2027-06-01", "2026-01-01")
