"""Pruebas unitarias de la validación de cédula y RUC con su dígito verificador."""

import pytest

from sri_descargas.domain.identification import is_valid_identification, mask_identification

# Identificaciones sintéticas con dígito verificador calculado; nunca son de contribuyentes reales
CEDULA = "1710034065"
RUC_NATURAL = "1710034065001"
RUC_PRIVATE = "1790012344001"
RUC_PUBLIC = "1760002520001"


@pytest.mark.tc("US-002/TC-012")
@pytest.mark.parametrize("value", [CEDULA, RUC_NATURAL])
def test_cedula_y_ruc_de_persona_natural_validos(value: str) -> None:
    assert is_valid_identification(value)


@pytest.mark.tc("US-002/TC-013")
@pytest.mark.parametrize("value", ["1710034066", "1710034066001"])
def test_cedula_o_ruc_natural_con_digito_verificador_invalido(value: str) -> None:
    assert not is_valid_identification(value)


@pytest.mark.tc("US-002/TC-014")
def test_ruc_de_sociedad_privada_valido() -> None:
    assert is_valid_identification(RUC_PRIVATE)


@pytest.mark.tc("US-002/TC-015")
def test_ruc_de_sociedad_publica_valido() -> None:
    assert is_valid_identification(RUC_PUBLIC)


@pytest.mark.tc("US-002/TC-016")
@pytest.mark.parametrize("value", ["1790012343001", "1760002530001"])
def test_ruc_de_sociedad_privada_o_publica_con_digito_invalido(value: str) -> None:
    assert not is_valid_identification(value)


@pytest.mark.tc("US-002/TC-017")
@pytest.mark.parametrize("value", ["1770034065", "1780034065", "1770034065001"])
def test_tercer_digito_7_u_8_no_corresponde_a_ningun_tipo(value: str) -> None:
    assert not is_valid_identification(value)


@pytest.mark.tc("US-002/TC-003")
@pytest.mark.parametrize(
    "value",
    ["17100340A5", "171003406", "17100340651", "171003406500", "", " 1710034065", "1710034065 "],
)
def test_identificacion_no_numerica_o_de_longitud_invalida(value: str) -> None:
    assert not is_valid_identification(value)


@pytest.mark.tc("US-002/TC-004")
def test_ruc_que_no_termina_en_001_se_rechaza() -> None:
    assert not is_valid_identification("1710034065002")


def test_los_digitos_arabes_no_se_aceptan_como_numericos() -> None:
    # str.isdigit() acepta caracteres como "٣"; la identificación solo admite 0-9
    assert not is_valid_identification("171003406٥")


def test_un_residuo_que_deja_digito_verificador_de_diez_nunca_es_valido() -> None:
    coefficients = (4, 3, 2, 7, 6, 5, 4, 3, 2)
    # Base de sociedad privada cuya suma ponderada deja residuo 1: no existe dígito válido
    base = next(
        f"179{n:06d}"
        for n in range(1_000_000)
        if sum(int(c) * k for c, k in zip(f"179{n:06d}", coefficients, strict=True)) % 11 == 1
    )

    assert not any(is_valid_identification(f"{base}{digit}001") for digit in range(10))


@pytest.mark.tc("US-002/TC-023")
@pytest.mark.parametrize(
    ("value", "masked"),
    [
        ("1710034065001", "17xxxxxxxx001"),
        ("1710034065", "17xxxxx065"),
        ("12345", "12345"),
        ("", ""),
    ],
)
def test_la_identificacion_se_oculta_conservando_dos_primeros_y_tres_ultimos(
    value: str, masked: str
) -> None:
    assert mask_identification(value) == masked
